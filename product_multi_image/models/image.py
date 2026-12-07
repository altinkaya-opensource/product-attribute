# © 2016 Pedro M. Baeza <pedro.baeza@tecnativa.com>
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl-3).

from odoo import api, fields, models


class Image(models.Model):
    _inherit = "base_multi_image.image"

    is_published = fields.Boolean(
        string="Published",
        default=True,
        help="If you uncheck this field, this image will not be shown in "
        "the website.",
    )

    attribute_value_ids = fields.Many2many(
        "product.attribute.value",
        "product_multi_image_attribute_value_rel",
        "image_id",
        "value_id",
        string="Attribute values",
        help="Leave empty for all variants. Match one selected value per attribute.",
    )
    image_template_id = fields.Many2one(
        "product.template",
        compute="_compute_image_template",
        store=True,
        index=True,
        ondelete="set null",
    )
    # Older upload clients still read and assign variant IDs.
    product_variant_ids = fields.Many2many(
        "product.product",
        compute="_compute_product_variants",
        inverse="_inverse_product_variants",
        string="Visible in these variants",
    )
    product_variant_count = fields.Integer(compute="_compute_product_variant_count")

    @api.depends("owner_id", "owner_model")
    def _compute_image_template(self):
        template_images = self.filtered(
            lambda image: image.owner_model == "product.template"
        )
        variant_images = self.filtered(
            lambda image: image.owner_model == "product.product"
        )
        templates = (
            self.env["product.template"]
            .browse(template_images.mapped("owner_id"))
            .exists()
        )
        variants = (
            self.env["product.product"]
            .browse(variant_images.mapped("owner_id"))
            .exists()
        )
        owners = {
            ("product.template", template.id): template.id for template in templates
        }
        owners.update(
            {("product.product", v.id): v.product_tmpl_id.id for v in variants}
        )
        for image in self:
            image.image_template_id = owners.get((image.owner_model, image.owner_id))

    def _matching_image_variants(self, variants):
        """Return variants matching at least one value of each selected attribute."""
        self.ensure_one()
        groups = {}
        for value in self.attribute_value_ids:
            groups.setdefault(value.attribute_id.id, set()).add(value.id)
        if not groups:
            return variants

        def matches(variant):
            values = (
                variant.product_template_attribute_value_ids.product_attribute_value_id.ids
            )
            return all(not accepted.isdisjoint(values) for accepted in groups.values())

        return variants.filtered(matches)

    @api.depends_context("active_test")
    @api.depends(
        "attribute_value_ids",
        "image_template_id.product_variant_ids.active",
        "image_template_id.product_variant_ids.product_template_attribute_value_ids",
    )
    def _compute_product_variants(self):
        for image in self:
            image.product_variant_ids = (
                image._matching_image_variants(
                    image.image_template_id.product_variant_ids
                )
                if image.attribute_value_ids
                else self.env["product.product"]
            )

    def _inverse_product_variants(self):
        for image in self:
            values = image.product_variant_ids.product_template_attribute_value_ids
            image.attribute_value_ids = values.product_attribute_value_id

    @api.depends("product_variant_ids")
    def _compute_product_variant_count(self):
        for image in self:
            image.product_variant_count = len(image.product_variant_ids)

    @api.depends("owner_id", "owner_model")
    def _show_technical(self):
        """Hide technical fields for product images"""
        res = super(Image, self)
        for img in self:
            ctx = self.env.context
            if "params" in ctx and ctx.get("model") in (
                "product.template",
                "product.product",
            ):
                img.show_technical = False
        return res
