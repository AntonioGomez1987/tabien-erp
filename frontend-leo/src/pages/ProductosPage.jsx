/**
 * @author Emerson Leonel Villacres Vallejo
 * @copyright 2026 Emerson Leonel Villacres Vallejo. Todos los derechos reservados.
 * Uso exclusivo para evaluación académica. Prohibido su uso comercial o redistribución.
 */

import { useEffect, useMemo, useState } from 'react';
import { Link, useNavigate, useSearchParams } from 'react-router-dom';
import { ChevronRight, Filter, Plus, Search } from 'lucide-react';
import Layout from '../components/Layout';
import StatusBadge from '../components/StatusBadge';
import { listarProductos } from '../services/productosService';
import { calcularInventarioPorProducto, listarInventarioLotes } from '../services/inventarioService';
import { formatCOP, formatCodigoProducto, formatNumero } from '../utils/formatters';

const POR_PAGINA = 6;

const SORT_FN = {
  precio_asc: (a, b) => a.precio - b.precio,
  precio_desc: (a, b) => b.precio - a.precio,
  inventario: (a, b) => b.inventario - a.inventario,
  nombre: (a, b) => a.nombre.localeCompare(b.nombre, 'es'),
};
const BTN_PAGE =
  'inline-flex min-h-[36px] items-center justify-center rounded-xl border border-[#E5E0D5] bg-white px-3.5 py-1.5 text-xs transition hover:bg-[#FAF8F3] disabled:cursor-not-allowed disabled:opacity-45';

export default function ProductosPage() {
  const [searchParams] = useSearchParams();
  const navigate = useNavigate();

  const [data, setData] = useState({
    productos: [],
    lotes: [],
    isDemo: false,
    loading: true,
    error: '',
  });
  const queryParam = searchParams.get('q');
  const [busqueda, setBusqueda] = useState(() => queryParam || '');
  const [prevQueryParam, setPrevQueryParam] = useState(queryParam);
  const [filtros, setFiltros] = useState({ estado: 'Todos', orden: 'nombre' });
  const [pagina, setPagina] = useState(1);

  if (queryParam !== prevQueryParam) {
    setPrevQueryParam(queryParam);
    if (queryParam !== null) {
      setBusqueda(queryParam);
      setPagina(1);
    }
  }

  useEffect(() => {
    let activo = true;
    (async () => {
      try {
        const [resProd, lotes] = await Promise.all([listarProductos(), listarInventarioLotes()]);
        if (activo) {
          setData({
            productos: resProd.items,
            lotes,
            isDemo: resProd.isDemoMode,
            loading: false,
            error: '',
          });
        }
      } catch (err) {
        if (activo) {
          setData((d) => ({
            ...d,
            loading: false,
            error: err.message || 'No se pudieron cargar los productos.',
          }));
        }
      }
    })();
    return () => {
      activo = false;
    };
  }, []);

  const { filtrados, totalPaginas, paginaSegura, paginados } = useMemo(() => {
    const q = busqueda.trim().toLowerCase();
    const lista = data.productos
      .map((prod) => {
        const codigoFormateado = formatCodigoProducto(prod.codigo);
        return {
          ...prod,
          codigoFormateado,
          inventario: calcularInventarioPorProducto(data.lotes, prod.codigo).unidadesDisponibles,
          estadoTexto: prod.disponible === false ? 'No disponible' : 'Disponible',
        };
      })
      .filter((prod) => {
        if (filtros.estado !== 'Todos' && prod.estadoTexto !== filtros.estado) return false;
        if (!q) return true;
        return [prod.nombre, prod.codigo, prod.codigoFormateado].some((v) =>
          v.toLowerCase().includes(q)
        );
      })
      .sort(SORT_FN[filtros.orden] || SORT_FN.nombre);

    const pages = Math.max(1, Math.ceil(lista.length / POR_PAGINA));
    const safePage = Math.min(pagina, pages);
    const inicio = (safePage - 1) * POR_PAGINA;
    return {
      filtrados: lista,
      totalPaginas: pages,
      paginaSegura: safePage,
      paginados: lista.slice(inicio, inicio + POR_PAGINA),
    };
  }, [data.productos, data.lotes, busqueda, filtros, pagina]);

  const setFiltro = (key) => (e) => {
    setFiltros((f) => ({ ...f, [key]: e.target.value }));
    setPagina(1);
  };

  return (
    <Layout isDemoMode={data.isDemo}>
      <header className="flex flex-col gap-4 border-b border-[#E5E0D5] pb-5 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <p className="text-xs font-medium text-[#7C766A]">Catálogo e inventario</p>
          <h1 className="mt-1 text-2xl font-bold tracking-tight text-[#1F1F1F] sm:text-3xl">
            Productos
          </h1>
        </div>
        <Link
          to="/productos/nuevo"
          className="inline-flex min-h-[44px] items-center justify-center gap-2 rounded-xl bg-[#D4AF37] px-4 py-2.5 text-sm font-semibold text-[#1F1F1F] transition hover:bg-[#C9A227]"
        >
          <Plus className="h-4 w-4" aria-hidden="true" /> Nuevo producto
        </Link>
      </header>

      <section className="mt-6 space-y-4">
        <div className="flex flex-col gap-3 sm:flex-row sm:items-center">
          <div className="relative flex-1">
            <Search
              className="pointer-events-none absolute top-1/2 left-3.5 h-4 w-4 -translate-y-1/2 text-[#8A8478]"
              aria-hidden="true"
            />
            <input
              type="search"
              value={busqueda}
              onChange={(e) => {
                setBusqueda(e.target.value);
                setPagina(1);
              }}
              placeholder="Buscar por nombre o código..."
              aria-label="Buscar producto por nombre o código"
              className="min-h-[44px] w-full rounded-xl border border-[#E5E0D5] bg-white py-2.5 pr-4 pl-10 text-sm focus:border-[#C9A227] focus:outline-none"
            />
          </div>

          <div className="flex flex-col gap-2 sm:flex-row sm:items-center">
            <div className="relative">
              <Filter
                className="pointer-events-none absolute top-1/2 left-3.5 h-4 w-4 -translate-y-1/2 text-[#6E6A61]"
                aria-hidden="true"
              />
              <select
                value={filtros.estado}
                onChange={setFiltro('estado')}
                aria-label="Filtrar por estado"
                className="min-h-[44px] w-full rounded-xl border border-[#E5E0D5] bg-white py-2.5 pr-8 pl-9 text-sm font-medium focus:border-[#C9A227] focus:outline-none sm:w-auto"
              >
                {['Todos', 'Disponible', 'No disponible'].map((op) => (
                  <option key={op} value={op}>
                    {op}
                  </option>
                ))}
              </select>
            </div>

            <label className="flex min-h-[44px] items-center justify-center gap-1.5 rounded-xl border border-[#E5E0D5] bg-white px-3.5 py-2 text-xs text-[#6E6A61]">
              Ordenar:
              <select
                value={filtros.orden}
                onChange={setFiltro('orden')}
                className="bg-transparent font-semibold text-[#1F1F1F] focus:outline-none"
              >
                <option value="nombre">Nombre</option>
                <option value="precio_asc">Menor precio</option>
                <option value="precio_desc">Mayor precio</option>
                <option value="inventario">Mayor inventario</option>
              </select>
            </label>
          </div>
        </div>

        <div className="flex flex-wrap items-center justify-between gap-2 text-xs text-[#7C766A]">
          <span className="font-medium text-[#6E6A61]">
            {filtrados.length} {filtrados.length === 1 ? 'producto' : 'productos'}
          </span>
          <span>Precios en pesos colombianos</span>
        </div>

        {data.error && (
          <div
            role="alert"
            className="rounded-2xl border border-[#F6D0D0] bg-[#FDECEC] px-4 py-3 text-sm text-[#B93838]"
          >
            {data.error}
          </div>
        )}

        <div className="overflow-hidden rounded-2xl border border-[#E5E0D5] bg-white">
          {data.loading ? (
            <p className="p-8 text-center text-sm text-[#6E6A61]">Cargando productos...</p>
          ) : paginados.length === 0 ? (
            <div className="p-10 text-center">
              <p className="text-sm font-medium text-[#1F1F1F]">
                No se encontraron productos con los filtros actuales.
              </p>
              <p className="mt-1 text-xs text-[#6E6A61]">
                Crea un nuevo producto para empezar a gestionar tu catálogo.
              </p>
            </div>
          ) : (
            <>
              <div className="hidden overflow-x-auto md:block">
                <table className="w-full border-collapse text-left">
                  <thead>
                    <tr className="border-b border-[#E5E0D5] bg-[#FAF8F3]/70 text-[11px] font-semibold tracking-wider text-[#7C766A] uppercase">
                      {['Producto', 'Precio', 'Vencimiento', 'Inventario'].map((h, i) => (
                        <th key={h} className={i === 0 ? 'px-6 py-3.5' : 'px-4 py-3.5'}>
                          {h}
                        </th>
                      ))}
                      <th className="px-4 py-3.5 text-center">Estado</th>
                      <th className="px-6 py-3.5 text-right">
                        <span className="visually-hidden">Detalle</span>
                      </th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-[#F0ECE2]">
                    {paginados.map((p) => (
                      <tr
                        key={p.id}
                        onClick={() => navigate(`/productos/${p.id}`)}
                        className="cursor-pointer transition hover:bg-[#FAF8F3]/80"
                      >
                        <th scope="row" className="px-6 py-4 font-normal">
                          <p className="text-sm font-semibold text-[#1F1F1F]">{p.nombre}</p>
                          <p className="mt-0.5 text-xs text-[#7C766A]">{p.codigoFormateado}</p>
                        </th>
                        <td className="px-4 py-4 text-sm font-medium">{formatCOP(p.precio)}</td>
                        <td className="px-4 py-4 text-sm text-[#4F4B43]">
                          {p.dias_vencimiento} {p.dias_vencimiento === 1 ? 'día' : 'días'}
                        </td>
                        <td className="px-4 py-4 text-sm text-[#4F4B43]">
                          {formatNumero(p.inventario)} unidades
                        </td>
                        <td className="px-4 py-4 text-center">
                          <StatusBadge status={p.estadoTexto} />
                        </td>
                        <td className="px-6 py-4 text-right">
                          <Link
                            to={`/productos/${p.id}`}
                            onClick={(e) => e.stopPropagation()}
                            aria-label={`Ver detalle de ${p.nombre}`}
                            className="inline-flex h-8 w-8 items-center justify-center rounded-lg text-[#9E978B] hover:bg-[#FAF6EC] hover:text-[#1F1F1F]"
                          >
                            <ChevronRight className="h-4 w-4" aria-hidden="true" />
                          </Link>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>

              <div className="divide-y divide-[#EFECE3] md:hidden">
                {paginados.map((p) => (
                  <Link
                    key={p.id}
                    to={`/productos/${p.id}`}
                    className="block p-4 hover:bg-[#FAF8F3]"
                  >
                    <div className="flex items-start justify-between gap-3">
                      <div>
                        <p className="text-[11px] font-medium text-[#7C766A]">
                          {p.codigoFormateado}
                        </p>
                        <h2 className="mt-0.5 text-base font-semibold text-[#1F1F1F]">{p.nombre}</h2>
                      </div>
                      <StatusBadge status={p.estadoTexto} />
                    </div>
                    <dl className="mt-3 grid grid-cols-3 gap-2 border-t border-[#F2EFE7] pt-3 text-xs">
                      <div>
                        <dt className="text-[11px] text-[#7C766A]">Precio</dt>
                        <dd className="mt-0.5 text-sm font-semibold">{formatCOP(p.precio)}</dd>
                      </div>
                      <div>
                        <dt className="text-[11px] text-[#7C766A]">Inventario</dt>
                        <dd className="mt-0.5 text-sm font-medium">
                          {formatNumero(p.inventario)} und.
                        </dd>
                      </div>
                      <div>
                        <dt className="text-[11px] text-[#7C766A]">Vence</dt>
                        <dd className="mt-0.5 text-sm font-medium">{p.dias_vencimiento} días</dd>
                      </div>
                    </dl>
                  </Link>
                ))}
              </div>
            </>
          )}

          {!data.loading && filtrados.length > 0 && (
            <div className="flex flex-wrap items-center justify-between gap-3 border-t border-[#E5E0D5] px-5 py-3.5 sm:px-6">
              <p className="text-xs text-[#6E6A61]">
                Página {paginaSegura} de {totalPaginas}
              </p>
              <div className="flex items-center gap-2">
                <button
                  type="button"
                  disabled={paginaSegura <= 1}
                  onClick={() => setPagina((p) => Math.max(1, p - 1))}
                  className={`${BTN_PAGE} font-medium text-[#4F4B43]`}
                >
                  Anterior
                </button>
                <button
                  type="button"
                  disabled={paginaSegura >= totalPaginas}
                  onClick={() => setPagina((p) => Math.min(totalPaginas, p + 1))}
                  className={`${BTN_PAGE} font-semibold text-[#1F1F1F]`}
                >
                  Siguiente
                </button>
              </div>
            </div>
          )}
        </div>
      </section>
    </Layout>
  );
}
