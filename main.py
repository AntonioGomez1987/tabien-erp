from controllers.cliente_controller import registrar_cliente, mostrar_clientes
from controllers.cuenta_cobro_controller import registrar_cuenta_cobro
from controllers.despacho_controller import (
    buscar_despachos_por_cuenta,
    mostrar_despachos,
)
from controllers.producto_controller import mostrar_productos, registrar_producto
from controllers.pendiente_controller import entregar_pedidos_listos, mostrar_pendientes
from controllers.produccion_controller import (
    editar_produccion,
    registrar_produccion,
    mostrar_producciones,

)
from controllers.inventario_controller import mostrar_inventario, mostrar_stock_productos

def mostrar_menu():

    print("============================")
    print("      TABIEN ERP")
    print("============================")

    print("1. Ver productos")
    print("2. Registrar producción")
    print("3. Ver producciones")
    print("4. Ver inventario")
    print("5. Ver stock por producto")
    print("6. Mostrar pendientes")
    print("7. Mostrar despachos")
    print("8. Registrar cliente")
    print("9. Mostrar clientes")
    print("10. Registrar cuenta de cobro")
    print("11. Salir")
    print("12. Registrar producto")
    print("13. Registrar entrega de pedido listo")
    print("14. Buscar despachos por cuenta")
    print("15. Editar produccion")


while True:

    mostrar_menu()

    opcion = input("Seleccione una opción: ")

    if opcion == "1":
        mostrar_productos()

    elif opcion == "2":
        registrar_produccion()

    elif opcion == "3":
        mostrar_producciones()

    elif opcion == "4":
        mostrar_inventario()

    elif opcion == "5":
        mostrar_stock_productos()

    elif opcion == "6":
        mostrar_pendientes()

    elif opcion == "7":
        mostrar_despachos()

    elif opcion == "8":
        registrar_cliente()

    elif opcion == "9":
        mostrar_clientes()

    elif opcion == "10":
        registrar_cuenta_cobro()

    elif opcion == "11":
        print("Hasta luego")
        break

    elif opcion == "12":
        registrar_producto()

    elif opcion == "13":
        entregar_pedidos_listos()

    elif opcion == "14":
        buscar_despachos_por_cuenta()

    elif opcion == "15":
        editar_produccion()

    else:
        print("Opción no valida")

