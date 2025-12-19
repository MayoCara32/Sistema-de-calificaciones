import uuid

class ClientIdCookieMiddleware:
    COOKIE_NAME = "client_id"

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)

        if not request.COOKIES.get(self.COOKIE_NAME):
            cid = str(uuid.uuid4())
            response.set_cookie(
                self.COOKIE_NAME,
                cid,
                max_age=60 * 60 * 24 * 365,  # 1 año
                samesite="Lax",
                secure=False,   # en local
                httponly=True,
            )
        return response
