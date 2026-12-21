from .models import PlatformSettings


def platform_brand(request):
    from django.utils.translation import get_language
    from apps.website.models import Revision

    assets = Revision.objects.filter(state="published", entry__slug="site",
                                     entry__language=get_language()).order_by("-pk")
    settings = PlatformSettings.objects.filter(pk=1).values("name", "color", "maintenance").annotate(
        site_logo=assets.filter(entry__kind="logo").values("pk")[:1],
        site_icon=assets.filter(entry__kind="favicon").values("pk")[:1],
    ).first()
    if settings is None:
        assets = assets.filter(entry__kind__in=["logo", "favicon"])
        settings = {"site_" + ("icon" if kind == "favicon" else "logo"): pk
                    for kind, pk in assets.values_list("entry__kind", "pk")}
    return {"branding": settings}
