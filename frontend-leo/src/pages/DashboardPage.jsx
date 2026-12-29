/**
 * @author Emerson Leonel Villacres Vallejo
 * @copyright 2026 Emerson Leonel Villacres Vallejo. Todos los derechos reservados.
 * Uso exclusivo para evaluación académica. Prohibido su uso comercial o redistribución.
 */

import { useCallback, useEffect, useMemo, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  AlertTriangle,
  Box,
  ChevronRight,
  HelpCircle,
  Layers,
  Plus,
  Users,
} from 'lucide-react';
import Layout from '../components/Layout';
import StatusBadge from '../components/StatusBadge';
import RegistrarLoteModal from '../components/RegistrarLoteModal';
import AyudaModal from '../components/AyudaModal';
import { listarClientes } from '../services/clientesService';
import { listarProductos } from '../services/productosService';
import { listarLotes } from '../services/produccionService';
import {
  aIsoLocal,
  diferenciaEnDias,
  formatFechaSaludo,
  formatNumero,
} from '../utils/formatters';

function obtenerSaludo() {
  const hora = new Date().getHours();
  if (hora < 12) return 'Buenos días';
  if (hora < 18) return 'Buenas tardes';
  return 'Buenas noches';
}

export default function DashboardPage() {
  const [clientes, setClientes] = useState([]);
  const [productos, setProductos] = useState([]);
  const [lotes, setLotes] = useState([]);
  const [isDemoMode, setIsDemoMode] = useState(false);
  const [cargando, setCargando] = useState(true);

  const [modalLoteAbierto, setModalLoteAbierto] = useState(false);
  const [ayudaAbierta, setAyudaAbierta] = useState(false);

  const cargarResumen = useCallback(async () => {
    const [resClientes, resProductos, resLotes] = await Promise.all([
      listarClientes(),
      listarProductos(),
      listarLotes(),
    ]);
    return {
      clientes: resClientes.items,
      productos: resProductos.items,
      lotes: resLotes,
      isDemoMode: Boolean(resClientes.isDemoMode || resProductos.isDemoMode),
    };
  }, []);

  const recargar = useCallback(async () => {
    setCargando(true);
    try {
      const data = await cargarResumen();
      setClientes(data.clientes);
      setProductos(data.productos);
      setLotes(data.lotes);
      setIsDemoMode(data.isDemoMode);
    } finally {
      setCargando(false);
    }
  }, [cargarResumen]);

  useEffect(() => {
    let activo = true;
    (async () => {
      try {
        const data = await cargarResumen();
        if (!activo) return;
        setClientes(data.clientes);
        setProductos(data.productos);
        setLotes(data.lotes);
        setIsDemoMode(data.isDemoMode);
      } finally {
        if (activo) setCargando(false);
      }
    })();
    return () => {
      activo = false;
    };
  }, [cargarResumen]);

  const kpis = useMemo(() => {
    const hoy = aIsoLocal(new Date());
    const clientesActivos = clientes.filter((c) => c.estado !== 'Inactivo').length;
    const productosDisponibles = productos.filter((p) => p.disponible !== false).length;

    const lotesVigentes = lotes.filter((l) => l.estado !== 'Vencido');
    const inventarioTotal = lotesVigentes.reduce(
      (sum, l) => sum + (Number(l.cantidad) || 0),
      0
    );

    const lotesPorVencer = lotesVigentes.filter((l) => {
      const dias = diferenciaEnDias(hoy, l.fecha_vencimiento);
      return dias >= 0 && dias <= 5;
    }).length;

    return {
      clientesActivos,
      totalProductos: productos.length,
      productosDisponibles,
      inventarioTotal,
      lotesPorVencer,
    };
  }, [clientes, productos, lotes]);

  const produccionReciente = useMemo(() => lotes.slice(0, 4), [lotes]);

  return (
    <Layout isDemoMode={isDemoMode}>
      {/* Cabecera de bienvenida */}
      <section className="flex flex-col gap-4 border-b border-[#E5E0D5] pb-6 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <p className="text-xs font-medium text-[#7C766A]">
            {formatFechaSaludo(new Date())}
          </p>
          <h1 className="mt-1 text-2xl font-bold tracking-tight text-[#1F1F1F] sm:text-3xl">
            {obtenerSaludo()}, Leonel
          </h1>
        </div>

        <div className="flex flex-wrap items-center gap-2.5">
          <button
            type="button"
            onClick={() => setAyudaAbierta(true)}
            className="inline-flex min-h-[42px] items-center gap-1.5 rounded-xl border border-[#E5E0D5] bg-white px-4 py-2 text-sm font-medium text-[#1F1F1F] transition hover:bg-[#FAF6EC]"
          >
            <HelpCircle className="h-4 w-4 text-[#6E6A61]" aria-hidden="true" />
            <span>Ayuda</span>
          </button>
          <button
            type="button"
            onClick={() => setModalLoteAbierto(true)}
            className="inline-flex min-h-[42px] items-center gap-2 rounded-xl bg-[#D4AF37] px-4 py-2 text-sm font-semibold text-[#1F1F1F] shadow-xs transition hover:bg-[#C9A227]"
          >
            <Plus className="h-4 w-4" aria-hidden="true" />
            <span>Nueva producción</span>
          </button>
        </div>
      </section>

      {/* Resumen del negocio */}
      <section aria-labelledby="resumen-heading" className="mt-6">
        <div className="mb-4">
          <h2 id="resumen-heading" className="text-base font-semibold text-[#1F1F1F]">
            Resumen del negocio
          </h2>
          <p className="text-xs text-[#7C766A]">Una vista rápida de la operación de hoy.</p>
        </div>

        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
          <Link
            to="/clientes"
            className="group rounded-2xl border border-[#E5E0D5] bg-white p-5 transition hover:border-[#D4AF37] hover:shadow-sm"
          >
            <div className="flex items-start justify-between">
              <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-[#F5ECD7] text-[#9A7008]">
                <Users className="h-5 w-5" aria-hidden="true" />
              </div>
              <ChevronRight
                className="h-4 w-4 text-[#A49E92] transition group-hover:translate-x-0.5 group-hover:text-[#1F1F1F]"
                aria-hidden="true"
              />
            </div>
            <p className="mt-4 text-xs font-medium text-[#6E6A61]">Clientes activos</p>
            <p className="mt-1 text-3xl font-bold tracking-tight text-[#1F1F1F]">
              {cargando ? '—' : formatNumero(kpis.clientesActivos)}
            </p>
            <p className="mt-1.5 text-xs font-medium text-[#9A7008]">
              {clientes.length} clientes registrados
            </p>
          </Link>

          <Link
            to="/productos"
            className="group rounded-2xl border border-[#E5E0D5] bg-white p-5 transition hover:border-[#D4AF37] hover:shadow-sm"
          >
            <div className="flex items-start justify-between">
              <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-[#F5ECD7] text-[#9A7008]">
                <Box className="h-5 w-5" aria-hidden="true" />
              </div>
              <ChevronRight
                className="h-4 w-4 text-[#A49E92] transition group-hover:translate-x-0.5 group-hover:text-[#1F1F1F]"
                aria-hidden="true"
              />
            </div>
            <p className="mt-4 text-xs font-medium text-[#6E6A61]">Productos</p>
            <p className="mt-1 text-3xl font-bold tracking-tight text-[#1F1F1F]">
              {cargando ? '—' : formatNumero(kpis.totalProductos)}
            </p>
            <p className="mt-1.5 text-xs text-[#7C766A]">
              {kpis.productosDisponibles} disponibles
            </p>
          </Link>

          <Link
            to="/productos"
            className="group rounded-2xl border border-[#E5E0D5] bg-white p-5 transition hover:border-[#D4AF37] hover:shadow-sm"
          >
            <div className="flex items-start justify-between">
              <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-[#F5ECD7] text-[#9A7008]">
                <Layers className="h-5 w-5" aria-hidden="true" />
              </div>
              <ChevronRight
                className="h-4 w-4 text-[#A49E92] transition group-hover:translate-x-0.5 group-hover:text-[#1F1F1F]"
                aria-hidden="true"
              />
            </div>
            <p className="mt-4 text-xs font-medium text-[#6E6A61]">Inventario</p>
            <p className="mt-1 text-3xl font-bold tracking-tight text-[#1F1F1F]">
              {cargando ? '—' : formatNumero(kpis.inventarioTotal)}
            </p>
            <p className="mt-1.5 text-xs text-[#7C766A]">Unidades disponibles</p>
          </Link>

          <Link
            to="/produccion"
            className="group rounded-2xl border border-[#E5E0D5] bg-white p-5 transition hover:border-[#D4AF37] hover:shadow-sm"
          >
            <div className="flex items-start justify-between">
              <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-[#F5ECD7] text-[#9A7008]">
                <AlertTriangle className="h-5 w-5" aria-hidden="true" />
              </div>
              <ChevronRight
                className="h-4 w-4 text-[#A49E92] transition group-hover:translate-x-0.5 group-hover:text-[#1F1F1F]"
                aria-hidden="true"
              />
            </div>
            <p className="mt-4 text-xs font-medium text-[#6E6A61]">Lotes por vencer</p>
            <p className="mt-1 text-3xl font-bold tracking-tight text-[#1F1F1F]">
              {cargando ? '—' : formatNumero(kpis.lotesPorVencer)}
            </p>
            <p className="mt-1.5 text-xs font-medium text-[#9A7008]">Próximos 5 días</p>
          </Link>
        </div>
      </section>

      {/* Producción reciente */}
      <section
        aria-labelledby="produccion-reciente-heading"
        className="mt-6 rounded-2xl border border-[#E5E0D5] bg-white"
      >
        <div className="flex items-center justify-between gap-4 border-b border-[#E5E0D5] px-5 py-4 sm:px-6">
          <div>
            <h2
              id="produccion-reciente-heading"
              className="text-base font-semibold text-[#1F1F1F]"
            >
              Producción reciente
            </h2>
            <p className="text-xs text-[#7C766A]">Lotes registrados esta semana</p>
          </div>
          <Link
            to="/produccion"
            className="inline-flex items-center gap-1 text-xs font-medium text-[#6E6A61] transition hover:text-[#1F1F1F]"
          >
            <span>Ver todos</span>
            <ChevronRight className="h-3.5 w-3.5" aria-hidden="true" />
          </Link>
        </div>

        <div className="divide-y divide-[#F0ECE2]">
          {produccionReciente.length === 0 ? (
            <div className="px-6 py-8 text-center text-sm text-[#6E6A61]">
              Aún no hay lotes de producción registrados.
            </div>
          ) : (
            produccionReciente.map((item) => (
              <div
                key={item.id}
                className="flex flex-col gap-2 px-5 py-3.5 transition hover:bg-[#FAF8F3]/60 sm:flex-row sm:items-center sm:justify-between sm:px-6"
              >
                <div className="flex items-center justify-between gap-3 sm:w-1/3">
                  <span className="text-sm font-semibold text-[#1F1F1F]">
                    Lote #{item.lote.replace(/^LOT-/i, '')}
                  </span>
                  <div className="sm:hidden">
                    <StatusBadge status={item.estado} />
                  </div>
                </div>
                <div className="flex items-center justify-between gap-4 sm:flex-1">
                  <span className="text-sm text-[#6E6A61]">{item.nombre_producto}</span>
                  <span className="text-sm font-medium text-[#1F1F1F] sm:text-[#6E6A61]">
                    {formatNumero(item.cantidad)} unidades
                  </span>
                </div>

                <div className="hidden sm:flex sm:w-28 sm:justify-end">
                  <StatusBadge status={item.estado} />
                </div>
              </div>
            ))
          )}
        </div>
        <div className="flex justify-end border-t border-[#E5E0D5] px-5 py-3.5 sm:px-6">
          <Link
            to="/produccion"
            className="text-xs font-semibold text-[#9A7008] transition hover:text-[#7D5B0A] hover:underline"
          >
            Ir al historial completo
          </Link>
        </div>
      </section>

      <RegistrarLoteModal
        open={modalLoteAbierto}
        onClose={() => setModalLoteAbierto(false)}
        onSuccess={recargar}
      />

      <AyudaModal open={ayudaAbierta} onClose={() => setAyudaAbierta(false)} />
    </Layout>
  );
}
