import json
import logging
import unittest
import requests
from configcatclient.configcatoptions import Hooks
from configcatclient.logger import Logger

from unittest import mock

from configcatclient.configfetcher import ConfigFetcher

logging.basicConfig(level=logging.WARN)
log = Logger('configcat', Hooks())

test_json = {"test": "json"}


def create_response(status_code, body='', headers=None):
    response = requests.Response()
    response.status_code = status_code
    response._content = body.encode('utf-8')
    response.headers.update(headers or {})
    return response


class ConfigFetcherTests(unittest.TestCase):
    def test_simple_fetch_success(self):
        with mock.patch.object(requests, 'get') as request_get:
            request_get.return_value = create_response(200, json.dumps(test_json))
            fetcher = ConfigFetcher(sdk_key='', log=log, mode='m')
            fetch_response = fetcher.get_configuration()
            self.assertTrue(fetch_response.is_fetched())
            self.assertEqual(test_json, fetch_response.entry.config)

    def test_fetch_not_modified_etag(self):
        with mock.patch.object(requests, 'get') as request_get:
            etag = 'test'
            fetcher = ConfigFetcher(sdk_key='', log=log, mode='m')

            request_get.return_value = create_response(200, json.dumps(test_json), {'ETag': etag})
            fetch_response = fetcher.get_configuration()
            self.assertTrue(fetch_response.is_fetched())
            self.assertEqual(test_json, fetch_response.entry.config)
            self.assertEqual(etag, fetch_response.entry.etag)

            request_get.return_value = create_response(304, headers={'ETag': etag})
            fetch_response = fetcher.get_configuration(etag)
            self.assertFalse(fetch_response.is_fetched())

            args, kwargs = request_get.call_args
            request_headers = kwargs.get('headers')
            self.assertEqual(request_headers.get('If-None-Match'), etag)

    def test_http_error(self):
        with mock.patch.object(requests, 'get') as request_get:
            request_get.side_effect = requests.HTTPError("error")
            fetcher = ConfigFetcher(sdk_key='', log=log, mode='m')
            fetch_response = fetcher.get_configuration()
            self.assertTrue(fetch_response.is_failed())
            self.assertTrue(fetch_response.is_transient_error)
            self.assertTrue(fetch_response.entry.is_empty())

    def test_exception(self):
        with mock.patch.object(requests, 'get') as request_get:
            request_get.side_effect = Exception("error")
            fetcher = ConfigFetcher(sdk_key='', log=log, mode='m')
            fetch_response = fetcher.get_configuration()
            self.assertTrue(fetch_response.is_failed())
            self.assertTrue(fetch_response.is_transient_error)
            self.assertTrue(fetch_response.entry.is_empty())

    def test_404_failed_fetch_response(self):
        with mock.patch.object(requests, 'get') as request_get:
            request_get.return_value = create_response(404)
            fetcher = ConfigFetcher(sdk_key='', log=log, mode='m')
            fetch_response = fetcher.get_configuration()
            self.assertTrue(fetch_response.is_failed())
            self.assertFalse(fetch_response.is_transient_error)
            self.assertFalse(fetch_response.is_fetched())
            self.assertTrue(fetch_response.entry.is_empty())

    def test_403_failed_fetch_response(self):
        with mock.patch.object(requests, 'get') as request_get:
            request_get.return_value = create_response(403)
            fetcher = ConfigFetcher(sdk_key='', log=log, mode='m')
            fetch_response = fetcher.get_configuration()
            self.assertTrue(fetch_response.is_failed())
            self.assertFalse(fetch_response.is_transient_error)
            self.assertFalse(fetch_response.is_fetched())
            self.assertTrue(fetch_response.entry.is_empty())

    def test_fetch_empty(self):
        with mock.patch.object(requests, 'get') as request_get:
            request_get.return_value = create_response(200, '')
            fetcher = ConfigFetcher(sdk_key='', log=log, mode='m')
            fetch_response = fetcher.get_configuration()
            self.assertFalse(fetch_response.is_fetched())
            self.assertTrue(fetch_response.is_failed())
            self.assertIn('Unexpected error occurred while trying to fetch config JSON', fetch_response.error)

    def test_fetch_null(self):
        with mock.patch.object(requests, 'get') as request_get:
            request_get.return_value = create_response(200, 'null')
            fetcher = ConfigFetcher(sdk_key='', log=log, mode='m')
            fetch_response = fetcher.get_configuration()
            self.assertFalse(fetch_response.is_fetched())
            self.assertTrue(fetch_response.is_failed())
            self.assertIn('Unexpected error occurred while trying to fetch config JSON', fetch_response.error)

    def test_retry_on_transient_http_error(self):
        with mock.patch.object(requests, 'get') as request_get:
            request_get.side_effect = [create_response(500), create_response(200, json.dumps(test_json))]
            fetcher = ConfigFetcher(sdk_key='', log=log, mode='m')
            fetch_response = fetcher.get_configuration()
            self.assertTrue(fetch_response.is_fetched())
            self.assertEqual(2, request_get.call_count)

    def test_retry_on_timeout(self):
        with mock.patch.object(requests, 'get') as request_get:
            request_get.side_effect = [requests.Timeout('timed out'), create_response(200, json.dumps(test_json))]
            fetcher = ConfigFetcher(sdk_key='', log=log, mode='m')
            fetch_response = fetcher.get_configuration()
            self.assertTrue(fetch_response.is_fetched())
            self.assertEqual(2, request_get.call_count)

    def test_retry_on_unexpected_error(self):
        with mock.patch.object(requests, 'get') as request_get:
            request_get.side_effect = [requests.ConnectionError('connection reset'),
                                       create_response(200, json.dumps(test_json))]
            fetcher = ConfigFetcher(sdk_key='', log=log, mode='m')
            fetch_response = fetcher.get_configuration()
            self.assertTrue(fetch_response.is_fetched())
            self.assertEqual(2, request_get.call_count)

    def test_retry_on_transient_http_error_both_fail(self):
        with mock.patch.object(requests, 'get') as request_get:
            request_get.return_value = create_response(500)
            fetcher = ConfigFetcher(sdk_key='', log=log, mode='m')
            fetch_response = fetcher.get_configuration()
            self.assertTrue(fetch_response.is_failed())
            self.assertTrue(fetch_response.is_transient_error)
            self.assertEqual(2, request_get.call_count)

    def test_no_retry_on_403(self):
        with mock.patch.object(requests, 'get') as request_get:
            request_get.return_value = create_response(403)
            fetcher = ConfigFetcher(sdk_key='', log=log, mode='m')
            fetch_response = fetcher.get_configuration()
            self.assertTrue(fetch_response.is_failed())
            self.assertFalse(fetch_response.is_transient_error)
            self.assertEqual(1, request_get.call_count)

    def test_no_retry_on_404(self):
        with mock.patch.object(requests, 'get') as request_get:
            request_get.return_value = create_response(404)
            fetcher = ConfigFetcher(sdk_key='', log=log, mode='m')
            fetch_response = fetcher.get_configuration()
            self.assertTrue(fetch_response.is_failed())
            self.assertFalse(fetch_response.is_transient_error)
            self.assertEqual(1, request_get.call_count)

    def test_server_side_etag(self):
        fetcher = ConfigFetcher(sdk_key='PKDVCLf-Hq-h-kCzMp-L7Q/HhOWfwVtZ0mb30i9wi17GQ',
                                log=log,
                                mode='m', base_url='https://cdn-eu.configcat.com')
        fetch_response = fetcher.get_configuration()
        etag = fetch_response.entry.etag
        self.assertIsNotNone(etag)
        self.assertNotEqual('', etag)
        self.assertTrue(fetch_response.is_fetched())
        self.assertFalse(fetch_response.is_not_modified())

        fetch_response = fetcher.get_configuration(etag)
        self.assertFalse(fetch_response.is_fetched())
        self.assertTrue(fetch_response.is_not_modified())

        fetch_response = fetcher.get_configuration('')
        self.assertTrue(fetch_response.is_fetched())
        self.assertFalse(fetch_response.is_not_modified())
