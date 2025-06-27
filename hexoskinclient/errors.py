class ApiError(Exception):
    pass


class MethodNotAllowedError(Exception):
    pass


class HttpError(Exception):
    def __init__(self, response=None):
        if response is not None:
            self.response = response

    def __str__(self):
        try:
            return str(self.response.json()["errors"])
        except Exception:
            return super().__str__()


class HttpClientError(HttpError):
    pass


class HttpBadRequestError(HttpClientError):
    pass


class HttpUnauthorizedError(HttpClientError):
    pass


class HttpForbiddenError(HttpClientError):
    pass


class HttpNotFoundError(HttpClientError):
    pass


class HttpMethodNotAllowedError(HttpClientError):
    pass


class HttpServerError(HttpError):
    pass


class HttpInternalServerError(HttpServerError):
    pass


class HttpNotImplementedError(HttpServerError):
    pass
