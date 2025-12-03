from wtforms import Form
from wtforms import StringField, EmailField, PasswordField, IntegerField
from wtforms import FloatField, BooleanField
from wtforms import validators

class UserForm (Form):
    matricula=IntegerField('Matricula',
        [validators.DataRequired(message='La matricula es obligatoria')]
    )
    
   ## nombre = StringField('Nombre', 
     ##   [validators.DataRequired(message='El campo es requerido')]
    ##)
    
    apellido = StringField('Apellido',
        [validators.DataRequired(message='El campo es requerido')]
    )
    
    correo = EmailField('Correo', 
        [validators.Email(message='Ingrese Correo válido')]
    )

class User2Form (Form):
    l1=IntegerField('  L1',
        [validators.DataRequired(message='El dato es necesario')]
    )

    l2=IntegerField('  L2')

class PedidoForm(Form):
    # cliente
    nombre = StringField('Nombre del cliente', [validators.DataRequired()])
    direccion = StringField('Dirección', [validators.DataRequired()])
    telefono = StringField('Teléfono', [validators.DataRequired()])

    # pizza
    tamano = StringField('Tamaño de pizza', [validators.DataRequired()])
    ingredientes = StringField('Ingredientes', [validators.Optional()])
    num_pizzas = IntegerField('Número de pizzas', [validators.DataRequired(), validators.NumberRange(min=1)])

class DatosPedido(Form):
    # cliente
    nombre = StringField('Nombre del cliente', [validators.DataRequired()])
    direccion = StringField('Dirección', [validators.DataRequired()])
    telefono = StringField('Teléfono', [validators.DataRequired()])

    # pizza
    tamano = StringField('Tamaño de pizza', [validators.DataRequired()])
    ingredientes = StringField('Ingredientes', [validators.Optional()])
    num_pizzas = IntegerField('Número de pizzas', [validators.DataRequired(), validators.NumberRange(min=1)])
     
class ProvedorForm(Form):
    id = IntegerField('ID', [
        validators.DataRequired(message='La ID es obligatoria')
    ])

    nombre = StringField('Nombre del proveedor', [
        validators.DataRequired(message='El nombre es obligatorio'),
        validators.Length(min=3, max=100, message='El nombre debe tener entre 3 y 100 caracteres')
    ])

    correo = EmailField('Correo', [
        validators.DataRequired(message='El correo es obligatorio'),
        validators.Email(message='Ingrese un correo válido')
    ])

    telefono = StringField('Teléfono', [
        validators.DataRequired(message='El teléfono es obligatorio'),
        validators.Length(min=10, max=10, message='El teléfono debe ser de 10 dígitos')
    ])

    estado = BooleanField('Estado', [
        validators.DataRequired(message='El estado es obligatorio')
    ])


    productos = StringField('productos', [
        validators.DataRequired(message='El producto es obligatorio'),
        validators.Length(min=10, max=10,)
    ])
