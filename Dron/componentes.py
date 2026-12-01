import time


def actualizar(datos, componentes):

    try:
        datos = dict(datos)
        componentes.clear()
    

        for nombre, valor in datos.items():
            componentes[nombre] = valor

        componentes["revision"] = time.ticks_ms()
    
    except:
        return
