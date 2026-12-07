# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
def migrate(cr, version):
    """Capture the old stored relation before product_variant_ids becomes computed."""
    cr.execute(
        """
        CREATE TEMP TABLE tmp_product_image_values AS
        SELECT DISTINCT r.base_multi_image_image_id AS image_id,
                        v.product_attribute_value_id AS value_id
          FROM base_multi_image_image_product_product_rel r
          JOIN product_variant_combination c USING (product_product_id)
          JOIN product_template_attribute_value v
            ON v.id = c.product_template_attribute_value_id
    """
    )
