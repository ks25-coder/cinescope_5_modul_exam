
from custom_requester.custom_requester import CustomRequester
from resources.base_urls import AUTH_BASE_URL


class UserApi(CustomRequester):

    def __init__(self, session):
        super().__init__(session, AUTH_BASE_URL)

    def get_user(self, user_locator, expected_status=200, **kwargs):
        return self.send_request(
            method="GET",
            endpoint=f"/user/{user_locator}",
            expected_status=expected_status,
            **kwargs
        )

    def create_user(self, user_data, expected_status=201, **kwargs):
        return self.send_request(
            method="POST",
            endpoint="/user",
            data=user_data,
            expected_status=expected_status,
            **kwargs
        )

    def delete_user(self, user_id, expected_status=200, **kwargs):
        return self.send_request(
            method="DELETE",
            endpoint=f"/user/{user_id}",
            expected_status=expected_status,
            **kwargs
        )

    def edit_user(self, user_id, user_data, expected_status=200, **kwargs):
        return self.send_request(
            method="PATCH",
            endpoint=f"/user/{user_id}",
            data=user_data,
            expected_status=expected_status,
            **kwargs
        )
