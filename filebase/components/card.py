from django_components import Component, register


@register("card")
class Card(Component):
    template_file = "card.html"

    def get_template_data(self, args, kwargs, slots, context):
        return {
            "extra_css": kwargs["extra_css"]
        }

