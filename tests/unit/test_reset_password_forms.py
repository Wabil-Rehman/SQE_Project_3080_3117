"""Unit tests for ResetPasswordRequestForm and ResetPasswordForm."""
import pytest
from werkzeug.datastructures import MultiDict

from app.auth.forms import ResetPasswordRequestForm, ResetPasswordForm


@pytest.mark.usefixtures("request_context")
class TestResetPasswordForms:

    def test_request_form_accepts_valid_email(self):
        form = ResetPasswordRequestForm(formdata=MultiDict({"email": "a@example.com"}))
        assert form.validate() is True

    @pytest.mark.parametrize("email", ["", "not-an-email", "a@"])
    def test_request_form_rejects_bad_email(self, email):
        form = ResetPasswordRequestForm(formdata=MultiDict({"email": email}))
        assert form.validate() is False
        assert "email" in form.errors

    def test_new_password_form_accepts_matching_passwords(self):
        form = ResetPasswordForm(formdata=MultiDict(
            {"password": "newpass", "password2": "newpass"}))
        assert form.validate() is True

    def test_new_password_form_rejects_mismatch(self):
        form = ResetPasswordForm(formdata=MultiDict(
            {"password": "newpass", "password2": "other"}))
        assert form.validate() is False
        assert "password2" in form.errors

    def test_new_password_form_rejects_empty(self):
        form = ResetPasswordForm(formdata=MultiDict({"password": "", "password2": ""}))
        assert form.validate() is False
        assert "password" in form.errors
