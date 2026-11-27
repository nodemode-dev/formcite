from app.store.errors import Invalid, NotFound


class NetworkOff(Invalid):
    pass


class NetworkError(Invalid):
    pass


class RemoteNotFound(NotFound):
    pass
