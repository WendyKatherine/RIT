from django.http import HttpRequest

theme_values = ("light", "dark", "system")
dic_theme_values = {"light": "claro", "dark": "oscuro", "system": "sistema"}


def get_cookie_theme(request: HttpRequest) -> str:
    cookie_theme = request.COOKIES.get("theme")

    if cookie_theme not in theme_values:
        cookie_theme = "light"
        return cookie_theme
    else:
        return cookie_theme


def theme_next_state(cookie_theme: str) -> str:
    i = theme_values.index(cookie_theme)
    next_value = (i + 1) % len(theme_values)

    return theme_values[next_value]


def theme_action_label(next_theme: str) -> str:
    """Return the Spanish label for the action that leads to next_theme."""
    return "Cambiar a tema " + dic_theme_values[next_theme]


THEME_STATUS_LABELS = {
    "light": "Tema claro",
    "dark": "Tema oscuro",
    "system": "Tema del sistema",
}


def theme_status_label(theme: str) -> str:
    """Return the Spanish status announced when a theme becomes active."""
    return THEME_STATUS_LABELS[theme]
