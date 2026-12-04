class LeadSourceMiddleware:
    """Remember the first page and UTM tags a visitor arrived with, so leads show where they came from."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        path = request.path
        if not path.startswith(("/admin", "/static", "/media", "/summernote")) and hasattr(request, "session"):
            if "landing_page" not in request.session:
                request.session["landing_page"] = request.get_full_path()[:255]
            for key in ("utm_source", "utm_campaign"):
                val = request.GET.get(key)
                if val:
                    request.session[key] = val[:80]
        return self.get_response(request)
