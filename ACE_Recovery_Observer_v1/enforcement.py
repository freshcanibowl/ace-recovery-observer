"""Synthetic composition boundary, not a Python sandbox or network service."""
from authority import AuthorityGateway
class MandatoryGateway:
    def __init__(self, local, authority, deployment):
        self.__route = AuthorityGateway(local, authority, deployment)
    def dispatch(self, request, signature):
        return self.__route.call(request, signature)
    def legacy(self, *args, **kwargs):
        return {'status':'DENY'}
