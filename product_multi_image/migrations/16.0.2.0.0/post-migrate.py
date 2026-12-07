# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
def migrate(cr, version):
    """Keep every attribute value, including those of archived variants."""
    cr.execute(
        """
        INSERT INTO product_multi_image_attribute_value_rel (image_id, value_id)
        SELECT image_id, value_id FROM tmp_product_image_values
        ON CONFLICT DO NOTHING
    """
    )
    cr.execute("DROP TABLE tmp_product_image_values")
