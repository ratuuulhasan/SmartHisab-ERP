import base64
import csv
from decimal import Decimal
from io import BytesIO, StringIO
from threading import Barrier
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta

import pytest
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.db import IntegrityError, close_old_connections, connection, connections, transaction
from django.utils import timezone
from openpyxl import load_workbook
from PIL import Image

from apps.authentication.models import User
from apps.catalogue import imports, services
from apps.catalogue.models import Attribute, Brand, Category, Component, Kind, Option, PriceGroup, PriceRule, Product, ProductImage, Unit, Variant
from apps.subscriptions.models import Coverage, MeterEvent
from apps.tenants.models import Branch, BranchAccess, Membership, Role
from apps.tenants.services import open_business

pytestmark = pytest.mark.django_db


@pytest.fixture
def shops(configured_trial, client):
    user = User.objects.create_user("catalogue@example.org")
    first, second = [open_business(user, name) for name in ("First shop","Second shop")]
    for shop in (first, second):
        Unit.objects.create(business=shop, name="Each", dimension="count")
    client.force_login(user)
    client.post("/switch/business/", {"id":first.pk})
    return user, first, second


def inputs(shop, sku="BOOT-42", **extra):
    return {"name":"Boot","kind":"simple","unit":shop.unit_set.get(name="Each").pk,"sku":sku,
            "retail":"35.50","minimum":"20.00","cost":"11.25","business_id":shop.pk,"branch_id":"", **extra}


def create(client, shop, sku="BOOT-42", **extra):
    response = client.post("/api/v1/products/", inputs(shop, sku, **extra), content_type="application/json")
    assert response.status_code == 201, response.content
    return Product.objects.get(pk=response.json()["id"])


def test_scoped_crud_lookup_filters_and_stale_form(shops,client):
    user,a,b = shops
    category = Category.objects.create(business=a,name="Shoes")
    brand = Brand.objects.create(business=a,name="One brand")
    product = create(client,a,"boot-42",barcode="0012345",category=category.pk,brand=brand.pk)
    assert client.get("/api/v1/products/barcode/",{"code":"0012345"}).json()["sku"] == "BOOT-42"
    assert client.get("/api/v1/products/",{"q":"0012345","category":category.pk,"brand":brand.pk,"kind":"simple"}).json()["count"] == 1
    assert client.get("/api/v1/products/",{"q":"missing"}).json()["count"] == 0
    assert client.post("/api/v1/products/",inputs(a,"Boot-42"),content_type="application/json").status_code == 400
    assert client.post("/api/v1/products/",inputs(a,"other",barcode="0012345"),content_type="application/json").status_code == 400
    assert a.product_set.count() == 1
    client.post("/switch/business/",{"id":b.pk})
    assert client.get(f"/api/v1/products/{product.pk}/").status_code == 404
    assert client.post(f"/catalogue/{a.pk}/manage/create/",inputs(a)).status_code == 403
    response=client.post("/api/v1/products/",inputs(b,category=category.pk),content_type="application/json")
    assert response.status_code == 400
    second = create(client,b,barcode="0012345")
    url = f"/api/v1/products/{second.pk}/"
    assert client.post("/api/v1/products/", [], content_type="application/json").status_code == 400
    assert client.patch(url, [{}], content_type="application/json").status_code == 400
    assert client.patch(url, {"business_id": b.pk, "active": "wrong"}, content_type="application/json").status_code == 400
    assert client.patch(url,{"business_id":b.pk,"active":False},content_type="application/json").status_code == 200
    assert client.get("/api/v1/products/barcode/",{"code":"0012345"}).status_code == 404
    assert client.get("/api/v1/products/",{"status":"archived"}).json()["count"] == 1
    assert client.patch(url,{"business_id":a.pk,"name":"Wrong"},content_type="application/json").status_code == 400


def test_variable_axes_option_validation_and_ui(shops,client):
    user,a,b = shops
    base=f"/catalogue/{a.pk}/"
    assert client.post(base+"manage/attribute/",{"name":"Size","branch_id":""}).status_code == 302
    size=Attribute.objects.get(business=a)
    assert client.post(base+"manage/option/",{"name":"42","attribute":size.pk,"branch_id":""}).status_code==302
    large=Option.objects.get(attribute=size)
    small=Option.objects.create(business=a,attribute=size,name="40")
    foreign=Attribute.objects.create(business=b,name="Size")
    bad=Option.objects.create(business=b,attribute=foreign,name="42")
    p=create(client,a,kind="variable",options=[large.pk])
    url=base+f"manage/variant/{p.pk}/"
    data={"sku":"BOOT-40","retail":"35.50","branch_id":"","options":[small.pk]}
    assert client.post(url,data).status_code==302
    for opts in ([large.pk],[small.pk,large.pk],[],[bad.pk]):
        res=client.post(url,{**data,"sku":"NEW","options":opts})
        assert res.status_code==200 and res.context["form"].errors
    assert p.variants.count()==2
    for path in (base,base+"setup/",base+f"product/{p.pk}/",base+"manage/create/"):
        assert client.get(path).status_code==200


def test_units_conversions_and_incompatible_families(shops,client):
    _,a,b=shops
    url=f"/catalogue/{a.pk}/manage/unit/"
    kg=Unit.objects.create(business=a,name="kg",dimension="mass")
    data={"name":"gram","dimension":"mass","factor":"0.001","root":kg.pk,"branch_id":""}
    assert client.post(url,data).status_code==302
    gram=Unit.objects.get(business=a,name="gram")
    assert gram.convert(Decimal("1500"),kg)==Decimal("1.5")
    for change in ({"factor":"0"},{"dimension":"count"},{"root":gram.pk},{"root":b.unit_set.get().pk}):
        res=client.post(url,{**data,"name":"bad",**change})
        assert res.status_code==200 and res.context["form"].errors
    with pytest.raises(ValidationError):
        gram.convert(Decimal("1"),a.unit_set.get(name="Each"))


def test_combo_components_service_rules_and_archive(shops,client):
    _,a,b=shops
    item=create(client,a)
    create(client,a,"LABOUR",kind="service")
    combo=create(client,a,"KIT",kind="combo",components="boot-42,2.5")
    assert combo.components.get().quantity==Decimal("2.5")
    for parts in ("","KIT,2","LABOUR,1","unknown,1","BOOT-42,0","BOOT-42,2\nBOOT-42,1"):
        res=client.post("/api/v1/products/",inputs(a,"OTHER",kind="combo",components=parts),content_type="application/json")
        assert res.status_code==400
    assert client.patch(f"/api/v1/products/{item.pk}/",{"business_id":a.pk,"active":False},content_type="application/json").status_code==400
    assert client.post(f"/catalogue/{a.pk}/manage/components/{combo.pk}/",{"components":"BOOT-42,3","branch_id":""}).status_code==302
    assert combo.components.get().quantity==3


def test_date_group_branch_and_quantity_precedence(shops,client):
    _,a,b=shops
    product=create(client,a)
    variant=product.variants.get()
    branch=Branch.objects.create(business=a,name="Store")
    group=PriceGroup.objects.create(business=a,name="Dealer")
    start=timezone.localdate()
    url=f"/catalogue/{a.pk}/manage/price/{variant.pk}/"
    data={"starts":start.isoformat(),"min_quantity":"1","scope":"global","group":group.pk,"amount":"32","branch_id":""}
    assert client.post(url,data).status_code==302
    assert client.post(url,data).context["form"].errors
    assert client.post(url,{**data,"amount":"10","min_quantity":"3"}).context["form"].errors
    client.post("/switch/branch/",{"id":branch.pk,"business":a.pk})
    data.update(scope="branch",branch_id=branch.pk,amount="31",group="")
    assert client.post(url,data).status_code==302
    assert client.post(url,{**data,"amount":"27","min_quantity":"10","group":group.pk}).status_code==302
    assert client.post(url,{**data,"amount":"25","min_quantity":"20","group":group.pk,"starts":start+timedelta(days=1)}).status_code==302
    def lookup(qty):
        return client.get("/api/v1/products/barcode/",{"code":variant.barcode,"group":group.pk,"quantity":qty}).json()["price"]
    assert lookup("1")=="31.00" and lookup("20")=="27.00"
    rule=PriceRule.objects.get(business=a,amount=27)
    url=f"/catalogue/{a.pk}/manage/edit-price/{rule.pk}/"
    assert client.post(url,{**data,"min_quantity":"10","group":group.pk,"amount":"26"}).status_code==302
    assert lookup("20")=="26.00"


def test_image_sanitization_storage_and_isolation(shops,client):
    _,a,b=shops
    product=create(client,a)
    root=f"/catalogue/{a.pk}/"
    url=root+f"manage/image/{product.pk}/"
    def upload(raw):
        return client.post(url,{"branch_id":"","alt":"Boot","image":SimpleUploadedFile("boot.png",raw)})
    assert upload(b"not an image").context["form"].errors
    image=BytesIO()
    Image.new("RGB",(8,8),"red").save(image,format="PNG")
    assert upload(image.getvalue()+b"unused-trailer").status_code==302
    row=ProductImage.objects.get()
    img_url=root+f"image/{row.pk}/"
    response=client.get(img_url)
    assert response["Content-Type"]=="image/jpeg" and response.content[:2]==b"\xff\xd8" and b"unused-trailer" not in response.content
    assert MeterEvent.objects.get().delta==len(response.content)
    client.post("/switch/business/",{"id":b.pk})
    assert client.get(img_url).status_code==403
    assert client.get(f"/catalogue/{b.pk}/image/{row.pk}/").status_code==404
    client.post("/switch/business/",{"id":a.pk})
    assert client.post(root+f"manage/remove-image/{row.pk}/",{"confirm":"on","branch_id":""}).status_code==302
    assert sum(MeterEvent.objects.values_list("delta",flat=True))==0 and not ProductImage.objects.exists()


def test_catalogue_rbac_cost_and_expiry(shops,client):
    _,a,b=shops
    create(client,a)
    worker=User.objects.create_user("cashier@example.org")
    role=Role.objects.create(business=a,name="cashier",grants=["product.view"])
    Membership.objects.create(business=a,user=worker,role=role)
    client.force_login(worker)
    client.post("/switch/business/",{"id":a.pk})
    assert "cost" not in client.get("/api/v1/products/barcode/",{"code":"BOOT-42"}).json()
    base=f"/catalogue/{a.pk}/"
    for path in ("manage/create/","labels/","import/"):
        assert client.get(base+path).status_code==403
    role.grants+=["product.edit"]
    role.save()
    res=client.post("/api/v1/products/",inputs(a,"NEW",cost="0"),content_type="application/json")
    assert res.status_code==400 and a.product_set.count()==1
    span=Coverage.objects.get(business=a)
    Coverage.objects.filter(pk=span.pk).update(starts=timezone.now()-timedelta(days=20),ends=timezone.now()-timedelta(days=10))
    assert client.get(base+"manage/create/").status_code==403
    assert client.get(base).status_code==200


def test_labels_and_validated_import_templates(shops,client):
    _,a,b=shops
    variant=create(client,a,barcode="000042").variants.get()
    base=f"/catalogue/{a.pk}/"
    for style,layout,mime in (("barcode","a4","image/svg+xml"),("qr","thermal","image/png")):
        response=client.post(base+"labels/",{"variants":[variant.pk],"copies":2,"style":style,"layout":layout})
        labels=response.context["labels"]
        assert len(labels)==2 and labels[0]["code"]=="000042"
        assert labels[0]["image"].startswith("data:"+mime)
        assert base64.b64decode(labels[0]["image"].split(",")[1])
    payload=["Sandal","simple","Each","","","S-10","0000123","10","0","",""]
    for ext in ("xlsx","csv"):
        raw=client.get(base+"template/"+ext+"/").content
        if ext=="xlsx":
            wb=load_workbook(BytesIO(raw))
            for n,row in enumerate([payload,payload],2):
                for col,x in enumerate(row,1):
                    wb.active.cell(n,col,x)
            out=BytesIO()
            wb.save(out)
            buf=out.getvalue()
        else:
            out=StringIO()
            csv.writer(out).writerows([imports.HEADERS,payload,payload])
            buf=out.getvalue().encode()
        res=client.post(base+"import/",{"file":SimpleUploadedFile("catalogue."+ext,buf)})
        rows=res.context["results"]
        assert rows[0]==(2,[]) and rows[1][0]==3 and rows[1][1]
    malformed=client.post(base+"import/",{"file":SimpleUploadedFile("bad.xlsx",b"wrong")})
    assert malformed.context["form"].errors and a.product_set.count()==1


def test_database_identifier_and_relation_constraints(shops,client):
    _,a,b=shops
    product=create(client,a)
    v=product.variants.get()
    for changes in ({"sku":v.sku.lower(),"barcode":"A"}, {"sku":"A","barcode":v.barcode.lower()}):
        with pytest.raises(IntegrityError),transaction.atomic():
            Variant.objects.create(business=a,product=product,combination="other",retail=1,**changes)
    if connection.vendor=="postgresql":
        with pytest.raises(IntegrityError),transaction.atomic():
            Product.objects.filter(pk=product.pk).update(unit=b.unit_set.get())


@pytest.mark.django_db(transaction=True)
def test_concurrent_duplicate_sku(configured_trial):
    if connection.vendor!="postgresql":
        pytest.skip("Requires independent PostgreSQL row locks")
    user=User.objects.create_user("race@example.org")
    shop=open_business(user,"Race")
    Unit.objects.create(business=shop,name="Each",dimension="count")
    data=inputs(shop)
    gate=Barrier(2)
    def attempt(i):
        close_old_connections()
        try:
            gate.wait(timeout=10)
            form,result=services.change(user,{"business":shop.pk},shop.pk,"","create",data)
            return result is not None
        finally:
            connections.close_all()
    with ThreadPoolExecutor(max_workers=2) as pool:
        assert sum(pool.map(attempt,range(2)))==1
    assert shop.product_set.count()==1 and shop.variant_set.count()==1
