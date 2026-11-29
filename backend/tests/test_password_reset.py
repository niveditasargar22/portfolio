import os
import unittest
from contextlib import nullcontext
from unittest.mock import Mock, patch

from flask import Flask
from werkzeug.security import check_password_hash

from controller import portfolio_controller
from models import portfolio_model


class PasswordResetTests(unittest.TestCase):
    def setUp(self):
        app = Flask(__name__)
        app.add_url_rule(
            "/password-reset",
            view_func=portfolio_controller.recover_admin_password,
            methods=["POST"],
        )
        self.client = app.test_client()

    @patch.object(portfolio_model, "reset_admin_password", return_value=False)
    def test_invalid_code_and_unknown_admin_have_same_response(self, reset_password):
        with patch.dict(os.environ, {"ADMIN_RECOVERY_CODE": "r" * 64}):
            invalid_code = self.client.post(
                "/password-reset",
                json={
                    "username": "admin",
                    "recovery_code": "wrong",
                    "password": "a-new-strong-password",
                },
            )
            unknown_admin = self.client.post(
                "/password-reset",
                json={
                    "username": "missing",
                    "recovery_code": "r" * 64,
                    "password": "a-new-strong-password",
                },
            )

        self.assertEqual(invalid_code.status_code, 401)
        self.assertEqual(invalid_code.get_json(), unknown_admin.get_json())
        reset_password.assert_called_once_with("missing", "a-new-strong-password")

    @patch.object(portfolio_model, "reset_admin_password", return_value=True)
    def test_valid_code_resets_password(self, reset_password):
        with patch.dict(os.environ, {"ADMIN_RECOVERY_CODE": "r" * 64}):
            response = self.client.post(
                "/password-reset",
                json={
                    "username": "admin",
                    "recovery_code": "r" * 64,
                    "password": "a-new-strong-password",
                },
            )

        self.assertEqual(response.status_code, 200)
        reset_password.assert_called_once_with("admin", "a-new-strong-password")

    @patch.object(portfolio_model, "reset_admin_password")
    def test_short_password_is_rejected(self, reset_password):
        response = self.client.post(
            "/password-reset",
            json={
                "username": "admin",
                "recovery_code": "r" * 64,
                "password": "short",
            },
        )

        self.assertEqual(response.status_code, 400)
        reset_password.assert_not_called()

    @patch.object(portfolio_model, "generate_password_hash")
    def test_model_hashes_password_only_after_existing_user_is_locked(
        self, hash_password
    ):
        cursor = Mock()
        cursor.fetchone.return_value = {"username": "admin"}
        cursor.rowcount = 1
        password = "a-new-strong-password"

        with patch.object(
            portfolio_model,
            "database_cursor",
            return_value=nullcontext(cursor),
        ):
            updated = portfolio_model.reset_admin_password("admin", password)

        self.assertTrue(updated)
        hash_password.assert_called_once_with(password)
        update_call = cursor.execute.call_args_list[1]
        self.assertIn("auth_version = auth_version + 1", update_call.args[0])
        self.assertEqual(update_call.args[1], (hash_password.return_value, "admin"))

    @patch.object(portfolio_model, "generate_password_hash")
    def test_model_does_not_hash_password_for_unknown_user(self, hash_password):
        cursor = Mock()
        cursor.fetchone.return_value = None

        with patch.object(
            portfolio_model,
            "database_cursor",
            return_value=nullcontext(cursor),
        ):
            updated = portfolio_model.reset_admin_password("missing", "password")

        self.assertFalse(updated)
        hash_password.assert_not_called()


if __name__ == "__main__":
    unittest.main()
