from django.test import TestCase
from django.conf import settings
from django.utils import translation

from map.models import Location
from suggestion.forms import LocationForm

from list.views import there_are_public_locations

class ListTestCase(TestCase):
    """
    Checks correct set up of the Location model.
    """
    def setUp(self):
        Location.objects.create(title='Public',
                                latitude=0,
                                longitude=0,
                                tags='tag1',
                                is_on_placem=True,
                                is_public=True)
        Location.objects.create(title='Private',
                                latitude=0,
                                longitude=0,
                                tags='tag2',
                                is_on_placem=False,
                                is_public=False)

    def test_there_are_public_locations(self):
        public = list(Location.objects.filter(title='Public').values())[0]
        private = list(Location.objects.filter(title='Private').values())[0]

        self.assertEqual(there_are_public_locations([public]), True)
        self.assertEqual(there_are_public_locations([private]), False)
        self.assertEqual(there_are_public_locations([private, public]), True)


class LocalizationTests(TestCase):
    """
    Checks that the German interface is translated on request (#21).
    """
    def test_german_is_the_default_language(self):
        response = self.client.get('/list/')
        self.assertContains(response, '<h1>Alle Orte</h1>')
        self.assertEqual(response['Content-Language'], 'de')

    def test_english_is_chosen_from_the_accept_language_header(self):
        response = self.client.get('/list/', HTTP_ACCEPT_LANGUAGE='en')
        self.assertContains(response, '<h1>All places</h1>')
        self.assertContains(response, 'Suggest a place')
        self.assertEqual(response['Content-Language'], 'en')

    def test_language_cookie_overrides_the_browser_language(self):
        self.client.cookies[settings.LANGUAGE_COOKIE_NAME] = 'en'
        response = self.client.get('/suggestion/?lat=1&lng=2')
        self.assertContains(response, '<h1>Suggest a new place</h1>')
        self.assertContains(response, 'Press Enter after typing a tag')
        # The templates look up fields by name, so the translated labels
        # must not break the special handling of the coordinate fields.
        self.assertContains(response, 'type="hidden" name="latitude" value="1"')
        self.assertNotContains(response, 'Latitude')

    def test_set_language_view_switches_the_language(self):
        response = self.client.post('/i18n/setlang/',
                                    {'language': 'en', 'next': '/list/'})
        self.assertRedirects(response, '/list/', fetch_redirect_response=False)
        response = self.client.get('/list/')
        self.assertContains(response, '<h1>All places</h1>')
        self.assertContains(response, 'value="de"')

    def test_map_popup_is_translated(self):
        Location.objects.create(title='Test', latitude=1, longitude=2, tags='kino',
                                is_on_placem=False, is_public=True)
        response = self.client.get('/', HTTP_ACCEPT_LANGUAGE='en')
        self.assertContains(response, 'Suggest a change')
        self.assertContains(response, 'window.suggestLinkText = "Suggest a new place here";')

    def test_model_and_form_labels_are_translated(self):
        with translation.override('en'):
            self.assertEqual(str(Location._meta.get_field('description').verbose_name),
                             'What makes this place special?')
            self.assertEqual(str(LocationForm()['tags'].help_text)[:29],
                             'Here you can enter tags that ')
        with translation.override('de'):
            self.assertEqual(str(Location._meta.get_field('description').verbose_name),
                             'Was macht diesen Ort besonders?')
