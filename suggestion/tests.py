from django.test import TestCase

from map.models import Location
from suggestion.forms import LocationForm
from suggestion.widgets import TagInput


class SuggestionTests(TestCase):
    def test_coordinates_from_map_are_preserved(self):
        response = self.client.get('/suggestion/?lat=51.5&lng=9.9')
        self.assertContains(response, 'type="hidden" name="latitude" value="51.5"')
        self.assertContains(response, 'type="hidden" name="longitude" value="9.9"')

    def test_invalid_suggestion_can_be_corrected(self):
        url = '/suggestion/?lat=51.5&lng=9.9'
        data = {'title': 'Jugendtreff', 'latitude': '51.5', 'longitude': '9.9',
                'tags': 'treff', 'homepage': 'invalid url'}
        response = self.client.post(url, data)

        self.assertEqual(response.status_code, 200)
        form = response.context['form']
        self.assertContains(response, form.errors['homepage'][0])
        self.assertContains(response, 'value="Jugendtreff"')
        self.assertFalse(Location.objects.exists())

        data['homepage'] = 'https://example.org/'
        response = self.client.post(url, data)
        self.assertRedirects(response, '/map', fetch_redirect_response=False)
        self.assertEqual(Location.objects.get().title, data['title'])

    def test_invalid_hidden_coordinate_is_editable(self):
        response = self.client.post('/suggestion/?lat=bad&lng=9.9',
                                    {'latitude': 'bad', 'longitude': '9.9'})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, response.context['form'].errors['latitude'][0])
        self.assertNotContains(response, 'type="hidden" name="latitude"')


class TagInputTests(TestCase):
    """
    Checks the chips input for the tags of a location (#37).
    """
    def test_suggestion_page_renders_chips_input(self):
        response = self.client.get('/suggestion/?lat=51.5&lng=9.9')
        self.assertContains(response, 'type="hidden" name="tags"')
        self.assertContains(response, 'data-tag-input="tags"')
        self.assertContains(response, 'data-tag-input-chips')
        self.assertContains(response, 'class="form-input" placeholder="Tag hinzufügen')
        self.assertContains(response, 'static/tag_input.js')

    def test_existing_tags_are_shown_as_chips(self):
        html = str(LocationForm(initial={'tags': 'kino treff'}).as_p())
        self.assertIn('type="hidden" name="tags" value="kino treff"', html)
        self.assertIn('<span class="chip-content">kino</span>', html)
        self.assertIn('<span class="chip-content">treff</span>', html)
        self.assertIn('data-tag-remove="treff"', html)

    def test_tags_are_joined_with_single_spaces(self):
        widget = TagInput()
        self.assertEqual(widget.value_from_datadict({'tags': '  kino   treff '}, {}, 'tags'),
                         'kino treff')
        self.assertEqual(widget.value_from_datadict({'tags': ''}, {}, 'tags'), '')
        self.assertEqual(widget.value_from_datadict({}, {}, 'tags'), '')

    def test_submitted_tags_are_saved_normalized(self):
        response = self.client.post('/suggestion/?lat=51.5&lng=9.9',
                                    {'title': 'Jugendtreff', 'latitude': '51.5',
                                     'longitude': '9.9', 'tags': 'treff  musik '})
        self.assertRedirects(response, '/map', fetch_redirect_response=False)
        self.assertEqual(Location.objects.get().tags, 'treff musik')
