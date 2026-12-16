from unittest import TestCase

from .media_storage import media_config


class MediaConfigTests(TestCase):
    def test_existing_storage_keeps_path_and_options(self):
        opts = {"endpoint_url": "https://s3.example.org", "bucket_name": "prod"}
        self.assertEqual(media_config(opts, ""), ("https://s3.example.org/prod/", opts))

    def test_r2_uses_public_domain_not_authenticated_endpoint(self):
        endpoint = "https://abc.r2.cloudflarestorage.com"
        opts = {"endpoint_url": endpoint, "bucket_name": "prod", "default_acl": "public-read"}
        url, result = media_config(opts, "images.example.org")
        self.assertEqual(url, "https://images.example.org/")
        self.assertEqual(result["custom_domain"], "images.example.org")
        self.assertEqual(result["endpoint_url"], endpoint)
        self.assertEqual(result["region_name"], "auto")
        self.assertIsNone(result["default_acl"])
        self.assertFalse(result["querystring_auth"])

    def test_partial_cutover_is_rejected(self):
        opts = {"endpoint_url": "https://abc.r2.cloudflarestorage.com", "bucket_name": "prod"}
        for host in ("", "http://bad.example", "images.example.org/path"):
            with self.assertRaises(ValueError):
                media_config(opts, host)
        with self.assertRaises(ValueError):
            media_config({"endpoint_url": "https://s3.example.org"}, "images.example.org")
