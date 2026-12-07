# © 2016 Pedro M. Baeza <pedro.baeza@tecnativa.com>
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl-3).

from odoo import Command, _, api, fields, models
from odoo.exceptions import UserError


class ProductProduct(models.Model):
    _name = "product.product"
    _inherit = [_name, "base_multi_image.owner"]

    # Make this field computed for getting only the available images
    image_ids = fields.Many2many(
        comodel_name="base_multi_image.image",
        compute="_compute_image_ids",
        inverse="_inverse_image_ids",
    )

    # image, image_medium, image_small fields are not available since 13.0

    @api.depends(
        "product_tmpl_id",
        "product_tmpl_id.image_ids",
        "product_tmpl_id.image_ids.attribute_value_ids",
        "product_template_attribute_value_ids",
    )
    def _compute_image_ids(self):
        for product in self:
            images = product.product_tmpl_id.image_ids.filtered(
                lambda image: image._matching_image_variants(product)
            )
            product.image_ids = [(6, 0, images.ids)]

    def _filter_by_media_attribute_values(self, attribute_values):
        """Match one chosen value per attribute; an empty scope includes all variants."""
        groups = {}
        for value in attribute_values:
            groups.setdefault(value.attribute_id.id, set()).add(value.id)
        if not groups:
            return self

        def matches(variant):
            values = (
                variant.product_template_attribute_value_ids.product_attribute_value_id.ids
            )
            return all(not accepted.isdisjoint(values) for accepted in groups.values())

        return self.filtered(matches)

    def write(self, vals):
        """M2M creates run before the inverse; give new images their owner and scope."""
        commands = vals.get("image_ids") or []
        if not isinstance(commands, list) or not any(
            isinstance(cmd, (tuple, list)) and cmd and cmd[0] == Command.CREATE
            for cmd in commands
        ):
            return super().write(vals)
        for product in self:
            ptavs = product.product_template_attribute_value_ids
            values = ptavs.product_attribute_value_id
            scoped = [
                Command.create(
                    {
                        "attribute_value_ids": [Command.set(values.ids)],
                        **cmd[2],
                        "owner_model": "product.template",
                        "owner_id": product.product_tmpl_id.id,
                    }
                )
                if cmd[0] == Command.CREATE
                else cmd
                for cmd in commands
            ]
            super(ProductProduct, product).write(dict(vals, image_ids=scoped))
        return True

    def _inverse_image_ids(self):
        for product in self:
            # Remember the list of images that were before changes
            previous_images = product.product_tmpl_id.image_ids.filtered(
                lambda image: image._matching_image_variants(product)
            )
            for image in product.image_ids:
                if isinstance(image.id, models.NewId):
                    # Image added
                    image.owner_id = product.product_tmpl_id.id
                    image.owner_model = "product.template"
                    image.attribute_value_ids = (
                        product.product_template_attribute_value_ids.product_attribute_value_id
                    )
                    image.create(image._convert_to_write(image._cache))
                else:
                    previous_images -= image
                    # Update existing records
                    values = image._convert_to_write(image._cache)
                    values.pop("product_variant_ids", None)
                    image.write(values)
            for image in previous_images:
                # Images removed
                all_variants = product.product_tmpl_id.with_context(
                    active_test=False
                ).product_variant_ids
                variants = image._matching_image_variants(all_variants) - product
                if not variants:
                    # Remove the image, as there's no variant that contains it
                    image.unlink()
                else:
                    # Leave the images for the rest of the variants
                    image.product_variant_ids = [(6, 0, variants.ids)]
                    if image._matching_image_variants(all_variants) != variants:
                        raise UserError(
                            _("Edit image attributes on the product template.")
                        )
            product.image_1920 = (
                False if len(product.image_ids) < 1 else product.image_ids[0].image_1920
            )

    def unlink(self):
        obj = self.with_context(bypass_image_removal=True)
        # Attribute-scoped images belong to the template and survive variant regeneration.
        return super(ProductProduct, obj).unlink()
