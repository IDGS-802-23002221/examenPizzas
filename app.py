from flask import Flask, render_template, request, redirect, url_for, flash, session
from datetime import datetime, date
from flask_wtf.csrf import CSRFProtect
from config import DevelopmentConfig
import forms
from models import db, Cliente, Pizza, Pedido, Detalle_pedido, DetalleTemporal


app = Flask(__name__)
app.config.from_object(DevelopmentConfig)


db.init_app(app) 
csrf=CSRFProtect(app)

@app.errorhandler(404)
def page_not_found(e):
    return render_template('404.html'), 404

@app.route("/", methods=['GET','POST'])
def index():
    form = forms.PedidoForm(request.form)
    form_detalle = forms.DetallePizzaForm(request.form)
    temporales = DetalleTemporal.query.all()

    fecha_filtro = request.args.get('fecha_filtro', date.today().isoformat())
    fecha_filtro_date = date.fromisoformat(fecha_filtro)

    ventas = db.session.query(Cliente.nombre, Pedido.total)\
        .join(Pedido, Pedido.id_cliente == Cliente.id_cliente)\
        .filter(db.func.date(Pedido.fecha) == fecha_filtro_date).all()
    
    total_dia = sum(v[1] for v in ventas)
    return render_template('index.html', form=form, form_detalle=form_detalle,
                           session_detalle=temporales, ventas=ventas,
                           total_dia=total_dia, fecha_filtro=fecha_filtro)

@app.route('/agregar', methods=['POST'])
def agregar():
    session['nombre'] = request.form.get('nombre', '')
    session['direccion'] = request.form.get('direccion', '')
    session['telefono'] = request.form.get('telefono', '')
    session['fecha'] = request.form.get('fecha', '')
    
    form_detalle = forms.DetallePizzaForm(request.form)

    if not form_detalle.tamanio.data or not form_detalle.ingredientes.data or not form_detalle.num_pizzas.data:
        flash('Completa tamaño, ingredientes y número de pizzas')
        return redirect(url_for('index'))
    
    tamanio = form_detalle.tamanio.data
    ingredientes_lista = form_detalle.ingredientes.data
    ingredientes = ', '.join(ingredientes_lista)
    num_pizzas = form_detalle.num_pizzas.data


    # calcular subtotal
    precios = {'Chica': 40, 'Mediana': 80, 'Grande':120}
    precio_base = precios[tamanio]
    subtotal = ( precio_base + 10 * len(ingredientes_lista)) * num_pizzas

    pizza = Pizza(
        tamanio=tamanio,
        ingredientes=ingredientes,
        precio=precio_base
    )
    db.session.add(pizza)
    db.session.flush()

    detalle = DetalleTemporal(
        tamanio = tamanio,
        ingredientes = ingredientes,
        num_pizzas = num_pizzas,
        subtotal = subtotal,
        id_pizza=pizza.id_pizza
    )
    db.session.add(detalle)
    db.session.commit()
    return redirect(url_for('index'))

@app.route('/quitar/<int:id>')
def quitar(id):
    detalle = DetalleTemporal.query.get(id)
    db.session.delete(detalle)
    db.session.commit()
    return redirect(url_for('index'))

@app.route('/terminar', methods=['POST'])
def terminar():
    nombre = session.get('nombre')
    direccion = session.get('direccion')
    telefono = session.get('telefono')
    fecha = session.get('fecha')

    # guardar cliente y obtener id 
    cliente = Cliente(
        nombre=nombre,
        direccion=direccion,
        telefono=telefono
        )
    db.session.add(cliente)
    db.session.flush() 

    # calcular total
    temporales = DetalleTemporal.query.all()
    total = sum(t.subtotal for t in temporales)

    # guarda pedido
    pedido = Pedido(
        id_cliente = cliente.id_cliente,
        fecha = fecha,
        total = total
    )
    db.session.add(pedido)
    db.session.flush()


    # temporales a detalle pedido 
    for t in temporales:
        detalle = Detalle_pedido(
            id_pedido = pedido.id_pedido,
            id_pizza = t.id_pizza,
            cantidad = t.num_pizzas,
            subtotal = t.subtotal
        )
        db.session.add(detalle)

    session.pop('nombre', None)
    session.pop('direccion', None)
    session.pop('telefono', None)
    session.pop('fecha', None)

    DetalleTemporal.query.delete()
    db.session.commit()
    flash(f'Pedido registrado correctamente. Total a pagar: ${total}')
    return redirect(url_for('index'))


if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
