"""Gestionnaires d'erreurs HTTP (pages conviviales)."""
from flask import Flask, render_template


def register_error_handlers(app: Flask) -> None:
    @app.errorhandler(403)
    def forbidden(_e):
        return render_template("errors/403.html"), 403

    @app.errorhandler(404)
    def not_found(_e):
        return render_template("errors/404.html"), 404
