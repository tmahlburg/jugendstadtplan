from django.test import TestCase

from map.models import Location
from map.views import str_to_viewpoint
from map.views import get_locations_from_tags
from map.views import build_tag_list


class LocationTestCase(TestCase):
    """
    Checks correct set up of the Location model.
    """
    def setUp(self):
        Location.objects.create(title='Test regular values',
                                latitude=12.3587,
                                longitude=5.1234,
                                tags='test1 test2 test3',
                                homepage='http://github.com',
                                is_on_placem=True,
                                is_public=True)
        Location.objects.create(title='Test near zero',
                                latitude=-0.0001,
                                longitude=0.0001,
                                tags='ein_test zwei_test drei_test',
                                homepage='http://startpage.com',
                                is_on_placem=False,
                                is_public=True)
        Location.objects.create(title='Test for tags',
                                latitude=1,
                                longitude=-1,
                                tags='ein_test test1 exklusiv',
                                homepage="http://example.com",
                                is_on_placem=False,
                                is_public=True)

    def test_objects_properly_created(self):
        regular = Location.objects.get(title='Test regular values')
        zero = Location.objects.get(title='Test near zero')
        tags = Location.objects.get(title='Test for tags')

        self.assertEqual(regular.latitude, 12.3587)
        self.assertEqual(regular.longitude, 5.1234)
        self.assertEqual(regular.tags, 'test1 test2 test3')
        self.assertEqual(regular.homepage, 'http://github.com')
        self.assertEqual(regular.is_on_placem, True)
        self.assertEqual(regular.is_public, True)
        self.assertEqual(zero.latitude, -0.0001)
        self.assertEqual(zero.longitude, 0.0001)
        self.assertEqual(zero.tags, 'ein_test zwei_test drei_test')
        self.assertEqual(zero.homepage, 'http://startpage.com')
        self.assertEqual(zero.is_on_placem, False)
        self.assertEqual(zero.is_public, True)
        self.assertEqual(tags.latitude, 1)
        self.assertEqual(tags.longitude, -1)
        self.assertEqual(tags.tags, 'ein_test test1 exklusiv')
        self.assertEqual(tags.homepage, 'http://example.com')
        self.assertEqual(tags.is_on_placem, False)
        self.assertEqual(tags.is_public, True)

    def test_get_locations_from_tags(self):
        regular = list(Location.objects.
                       filter(title='Test regular values').values())[0]
        zero = list(Location.objects.
                    filter(title='Test near zero').values())[0]
        tags = list(Location.objects.
                    filter(title='Test for tags').values())[0]
        locations_test1 = [tags, regular]
        self.assertEqual(get_locations_from_tags('test1'), locations_test1)
        locations_test2 = [tags, zero]
        self.assertEqual(get_locations_from_tags('ein_test'), locations_test2)
        locations_test3 = [tags]
        self.assertEqual(get_locations_from_tags('exklusiv'), locations_test3)

    def test_build_tag_list(self):
        location_list = [list(Location.objects.
                              filter(title='Test regular values').values())[0],
                         list(Location.objects.
                              filter(title='Test near zero').values())[0],
                         list(Location.objects.
                              filter(title='Test for tags').values())[0]]
        result_1 = [{'name': 'drei_test',
                     'included': True},
                    {'name': 'ein_test',
                     'included': False},
                    {'name': 'exklusiv',
                     'included': False},
                    {'name': 'test1',
                     'included': True},
                    {'name': 'test2',
                     'included': True},
                    {'name': 'test3',
                     'included': False},
                    {'name': 'zwei_test',
                     'included': True}]
        self.assertEqual(build_tag_list(location_list,
                                        'test1,test2,zwei_test,drei_test'),
                         result_1)


class TestMap(TestCase):
    """
    Checks helper functions of the map app.
    """
    def test_str_to_viewpoint(self):
        self.assertEqual(str_to_viewpoint('5.12,0.14,20'), ([5.12, 0.14], 20))
        self.assertEqual(str_to_viewpoint('-10.11,-9.3,1'),
                         ([-10.11, -9.3], 1))
        self.assertEqual(str_to_viewpoint('2,-9,10.99'), ([2, -9], 10))
        with self.assertRaises(ValueError):
            str_to_viewpoint('100.34,1,9')
        with self.assertRaises(ValueError):
            str_to_viewpoint('1,-90.01,14')


class TestMapPopup(TestCase):
    """
    Checks that the Leaflet popups use the Spectre.css markup and stylesheet
    of the rest of the site instead of Leaflet's default look (#38).
    """
    def setUp(self):
        Location.objects.create(title='Popuport',
                                latitude=1,
                                longitude=2,
                                tags='kino treff',
                                description='Ein Kino und Treff.',
                                homepage='http://example.com',
                                address='Musterstraße 1',
                                opening_hours='9-17 Uhr',
                                is_on_placem=True,
                                is_public=True)

    def test_popup_uses_spectre_markup(self):
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'static/map/popup.css')
        self.assertContains(response, '<div class="popup-card">')
        self.assertContains(response, '<div class="card-title h5">Popuport</div>')
        self.assertContains(response, '<span class="chip">kino</span>')
        self.assertContains(response, '<span class="chip">treff</span>')
        self.assertContains(response, 'class="card-body"')
        self.assertContains(response, 'class="popup-address"')
        self.assertContains(response, 'class="popup-opening-hours"')
        self.assertContains(response, 'class="card-footer"')
        self.assertContains(response,
                           'class="btn btn-link btn-sm" href="http://example.com"')
        self.assertContains(response, 'class="btn btn-sm" href="/propose_change?id=1"')
        self.assertNotContains(response, '<container')
        self.assertNotContains(response, 'Tags: <i>')
