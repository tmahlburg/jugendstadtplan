from django import forms


def split_tags(value):
    """
    Splits a space separated tag string into a list of single tags.
    """
    return value.split() if value else []


class TagInput(forms.TextInput):
    """
    Input for the tags of a location that shows the tags as removable
    chips (see the chips component of Spectre.css) while they are stored
    as a space separated string, as the Location model expects. The
    hidden input carries the value, the visible input next to the chips
    is only used to type new tags (see static/tag_input.js).
    """

    template_name = 'suggestion/widgets/tag_input.html'

    def get_context(self, name, value, attrs):
        context = super().get_context(name, value, attrs)
        widget = context['widget']
        # The CSS class (added with widget_tweaks in the template) belongs
        # to the visible input for new tags, not to the hidden input.
        widget['input_class'] = widget['attrs'].pop('class', '')
        widget['tags'] = split_tags(value)
        return context

    def value_from_datadict(self, data, files, name):
        # Collapse runs of whitespace so 'a  b ' is saved as 'a b'.
        return ' '.join(split_tags(data.get(name)))
