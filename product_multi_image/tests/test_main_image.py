# Copyright 2026 Ahmet Yiğit Budak (https://github.com/yibudak)
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

import base64
from io import BytesIO

from PIL import Image

from odoo.tests import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestMainImage(TransactionCase):
    def _image(self, color):
        stream = BytesIO()
        Image.new("RGB", (8, 8), color).save(stream, format="PNG")
        return base64.b64encode(stream.getvalue())

    def test_first_gallery_image_becomes_the_main_image(self):
        """An empty gallery that was already read must not clear the image."""
        template = self.env["product.template"].create(
            {"name": "Main image", "image_1920": self._image("red")}
        )
        self.assertFalse(template.image_ids)
        template.write(
            {
                "image_ids": [
                    (
                        0,
                        0,
                        {
                            "name": "First",
                            "owner_model": "product.template",
                            "image_1920": self._image("blue"),
                        },
                    )
                ]
            }
        )
        self.assertTrue(template.image_1920)
        self.assertEqual(template.image_1920, template.image_ids.image_1920)
