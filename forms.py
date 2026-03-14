from wtforms import Form 
from wtforms import StringField, IntegerField, SelectMultipleField, RadioField, DateField
from wtforms import validators
from wtforms.widgets import CheckboxInput, ListWidget

class PedidoForm(Form):
    nombre = StringField('nombre')
    direccion = StringField('direccion')
    telefono = StringField('telefono')
    fecha = DateField('fecha', validators=[validators.Optional()])

class DetallePizzaForm(Form):
    tamanio = RadioField('Tamaño Pizza', coerce=str, choices=[
        ('Chica','chica $40'),
        ('Mediana','mediana $80'),
        ('Grande','grande $120')
    ])

    ingredientes = SelectMultipleField('Ingredientes', coerce=str, choices = [
        ('Jamon','jamon $10'),
        ('Pinia','Piña $10'),
        ('Champs','champiñones $10')
    ],
        widget=ListWidget(prefix_label=False),   
        option_widget=CheckboxInput()
    )

    num_pizzas = IntegerField('Num. de Pizzas', validators=[ validators.Optional()
    ])
