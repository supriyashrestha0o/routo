
from pathlib import Path

import firebase_admin
from firebase_admin import credentials
from django.conf import settings


def get_firebase_app():
    try:
        return firebase_admin.get_app()
    except ValueError:
        credential_path = (
            Path(settings.BASE_DIR)
            / "secrets"
            / "firebase-service-account.json"
        )

        if not credential_path.exists():
            raise FileNotFoundError(
                f"Firebase service account not found: {credential_path}"
            )

        credential = credentials.Certificate(str(credential_path))

        return firebase_admin.initialize_app(credential)
