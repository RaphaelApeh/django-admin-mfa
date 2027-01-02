from django import forms
from django.template import Library
from django.forms import BoundField, Form
from unfold.widgets import UnfoldAdminPasswordWidget, UnfoldAdminTextInputWidget


register = Library()


def _to_unfold_widget(bound_field):
    field = bound_field.field
    widget = field.widget
    nw_widget = None
    match widget:
        case forms.TextInput:
            nw_widget = UnfoldAdminTextInputWidget
        case forms.PasswordInput:
            nw_widget = UnfoldAdminPasswordWidget
        case _:
            nw_widget = UnfoldAdminTextInputWidget
    bound_field.field.widget = nw_widget((widget.attrs or {}).copy())
    return bound_field


def do_field_filter(value):
    if not isinstance(value, (BoundField, Form)):
        return value
    if isinstance(value, BoundField):
        return _to_unfold_widget(value)
    for b_field in value:
        b_field = _to_unfold_widget(b_field)
    return value


register.filter("unfold_filter", do_field_filter)
