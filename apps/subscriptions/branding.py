from .models import PlatformSettings


def platform_brand(request):
    return {"branding": PlatformSettings.objects.filter(pk=1).values("name", "color", "maintenance").first()}
