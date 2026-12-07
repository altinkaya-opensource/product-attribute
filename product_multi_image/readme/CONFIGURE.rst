You can manage your images at Product template level:

#. Go to *Sales > Products > Products* and choose a product template.
#. Go to the *Images* tab.
#. Add a new image or edit the existing ones.
#. Select attribute values to limit the image to matching variants. A variant
   must match one selected value of each attribute. Leave the field empty
   to show the image for every variant.
#. Refresh the page.
#. The first image in the collection is the main image for the product
   template.

Going to product variants form, you can manage also your images, but take
into account this behaviour:

#. Go to *Sales > Products > Product Variants* and choose a product variant.
#. If you add an image here, the image is actually added to the product
   template using this variant's attribute values.
#. When editing an existing image, the image is changed generally for all
   the variants where is enabled, not only for this variant.
#. When removing an image from this form, if the image is only in this variant,
   the image is removed. Otherwise, the image gets restricted to the rest of
   the remaining variants when attribute values can express that selection.

.. image:: https://odoo-community.org/website/image/ir.attachment/5784_f2813bd/datas
   :alt: Try me on Runbot
   :target: https://runbot.odoo-community.org/runbot/135/9.0
