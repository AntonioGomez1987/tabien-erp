{/*
 * @author Emerson Leonel Villacres Vallejo
 * @copyright 2026 Emerson Leonel Villacres Vallejo. Todos los derechos reservados.
 * Uso exclusivo para evaluación académica. Prohibido su uso comercial o redistribución.
 */}




import { useEffect, useId, useRef, useState } from 'react';
import { Link, useNavigate, useParams } from 'react-router-dom';
import { AlertTriangle, Check, Loader2 } from 'lucide-react';
import Layout from '../components/Layout';
import { actualizarProducto, crearProducto, listarProductos, obtenerProducto } from '../services/productosService';
import { formatCodigoProducto, normalizarCodigoApi } from '../utils/formatters';

const INPUT_CLS = 'erp-input min-h-[44px] w-full rounded-xl border bg-white px-3.5 py-2.5 text-sm text-[#1F1F1F] transition focus:outline-none';
const INICIAL = { codigo: 'EMP-007', nombre: '', precio: '', dias_vencimiento: '', descripcion: '', disponible: true };
const REQUERIDOS = ['codigo', 'nombre', 'precio', 'dias_vencimiento'];

const REGLAS = {
  codigo: (v) =>
    !v
      ? 'El codigo del producto es obligatorio.'
      : !/^[A-Z]+\d+[A-Z]*$/.test(normalizarCodigoApi(v))
        ? 'Usa letras seguidas de números (ej. EMP-007 o EMP007).'
        : '',
  nombre: (v) => (v ? '' : 'El nombre del producto es obligatorio'),
  precio: (v) => (!v || Number.parseInt(v, 10) <= 0 ? 'Ingresa un precio mayor que cero.' : ''),
  dias_vencimiento: (v) => (!v || Number.parseInt(v, 10) <= 0 ? 'Ingresa un valor mayor que cero' : ''),
};

function Field({ id, label, required, error, children }) {
  return (
    <div>
      <label htmlFor={id} className="mb-1.5 block text-sm font-medium text-[#1F1F1F]">
        {label} {required && <span className="text-[#B93838]">*</span>}
      </label>
      {children}
      {error && (
        <p className="mt-1.5 flex items-center gap-1.5 text-xs text-[#9E3A38]">
          <AlertTriangle className="h-3.5 w-3.5 shrink-0" aria-hidden="true" /> {error}
        </p>
      )}
    </div>
  );
}

export default function ProductoFormPage() {
  const { id } = useParams();
  const esEdicion = Boolean(id);
  const navigate = useNavigate();
  const formRef = useRef(null);
  const headingId = useId();

  const [form, setForm] = useState(INICIAL);
  const [meta, setMeta] = useState({ loading: true, isDemo: false, saving: false, error: '' });
  const [tocados, setTocados] = useState({});
  const [errores, setErrores] = useState({});

  useEffect(() => {
    let activo = true;
    (async () => {
      setMeta((m) => ({ ...m, loading: true, error: '' }));
      try {
        if (esEdicion) {
          const { item: p, isDemoMode } = await obtenerProducto(id);
          if (!activo) return;
          setForm({
            codigo: formatCodigoProducto(p.codigo),
            nombre: p.nombre || '',
            precio: String(p.precio || ''),
            dias_vencimiento: String(p.dias_vencimiento || ''),
            descripcion: p.descripcion || '',
            disponible: p.disponible !== false,
          });
          setMeta({ loading: false, isDemo: isDemoMode, saving: false, error: '' });
        } else {
          const { items, isDemoMode } = await listarProductos();
          if (!activo) return;
          setForm((prev) => ({ ...prev, codigo: `EMP-${String(items.length + 1).padStart(3, '0')}` }));
          setMeta({ loading: false, isDemo: isDemoMode, saving: false, error: '' });
        }
      } catch (err) {
        if (activo) setMeta((m) => ({ ...m, loading: false, error: err.message || 'No se pudo cargar el producto.' }));
      }
    })();
    return () => { activo = false; };
  }, [esEdicion, id]);

  const validarCampo = (campo, vals) => REGLAS[campo]?.(String(vals[campo] ?? '').trim()) || '';

  const handleChange = (campo) => (e) => {
    let val = e.target.value;
    if (campo === 'codigo') val = val.toUpperCase();
    if (campo === 'precio' || campo === 'dias_vencimiento') val = val.replace(/[^\d]/g, '');
    const next = { ...form, [campo]: val };
    setForm(next);
    if (tocados[campo] || errores[campo]) setErrores((prev) => ({ ...prev, [campo]: validarCampo(campo, next) }));
  };

  const handleBlur = (campo) => () => {
    setTocados((prev) => ({ ...prev, [campo]: true }));
    setErrores((prev) => ({ ...prev, [campo]: validarCampo(campo, form) }));
  };

  const inputProps = (campo, extra = {}) => ({
    id: campo, name: campo, required: true, value: form[campo],
    onChange: handleChange(campo), onBlur: handleBlur(campo),
    'aria-invalid': Boolean(errores[campo]),
    className: `${INPUT_CLS} ${errores[campo] ? 'border-[#B94A48] bg-[#FFFDFC]' : 'border-[#E5E0D5] focus:border-[#C9A227]'}`,
    ...extra,
  });

  const handleSubmit = async (e) => {
    e.preventDefault();
    setMeta((m) => ({ ...m, error: '' }));

    const nextErrores = Object.fromEntries(
      REQUERIDOS.map((c) => [c, validarCampo(c, form)]).filter(([, msg]) => msg)
    );
    setTocados(Object.fromEntries(REQUERIDOS.map((c) => [c, true])));
    setErrores(nextErrores);

    const primero = Object.keys(nextErrores)[0];
    if (primero) return formRef.current?.querySelector(`[name="${primero}"]`)?.focus();

    setMeta((m) => ({ ...m, saving: true }));
    try {
      const res = esEdicion ? await actualizarProducto(id, form) : await crearProducto(form);
      navigate(`/productos/${esEdicion ? id : res.item.id}`);
    } catch (err) {
      setMeta((m) => ({ ...m, saving: false, error: err.message || 'No se pudo guardar el producto.' }));
    }
  };

  return (
    <Layout isDemoMode={meta.isDemo}>
      <header className="flex flex-wrap items-center justify-between gap-4 border-b border-[#E5E0D5] pb-5">
        <div>
          <p className="text-xs font-medium text-[#7C766A]">
            <Link to="/productos" className="hover:underline">Productos</Link> / {esEdicion ? 'Editar' : 'Nuevo'}
          </p>
          <h1 className="mt-1 text-2xl font-bold tracking-tight text-[#1F1F1F] sm:text-3xl">
            {esEdicion ? 'Editar producto' : 'Nuevo producto'}
          </h1>
        </div>
        <Link to={esEdicion ? `/productos/${id}` : '/productos'} className="text-sm font-medium text-[#6E6A61] hover:text-[#1F1F1F]">
          Cancelar
        </Link>
      </header>

      <div className="mx-auto mt-6 max-w-2xl rounded-2xl border border-[#E5E0D5] bg-white p-5 sm:p-8">
        {meta.loading ? (
          <p className="py-12 text-center text-sm text-[#6E6A61]">Cargando información del producto...</p>
        ) : (
          <form ref={formRef} onSubmit={handleSubmit} aria-labelledby={headingId} noValidate>
            <h2 id={headingId} className="text-base font-semibold text-[#1F1F1F]">Informacion del producto</h2>
            <p className="mt-1 text-xs text-[#7C766A]">Define los datos comerciales y la vida útil del producto.</p>

            {meta.error && (
              <div role="alert" className="mt-4 flex items-center gap-2 rounded-xl border border-[#F6D0D0] bg-[#FDECEC] px-4 py-3 text-sm text-[#B93838]">
                <AlertTriangle className="h-4 w-4 shrink-0" aria-hidden="true" /> {meta.error}
              </div>
            )}

            <div className="mt-6 space-y-4">
              <Field id="codigo" label="Código" required error={errores.codigo}>
                <input {...inputProps('codigo', { type: 'text', spellCheck: false, placeholder: 'EMP-007', className: `${INPUT_CLS} border-[#E5E0D5] font-medium focus:border-[#C9A227]` })} />
              </Field>
              <Field id="nombre" label="Nombre" required error={errores.nombre}>
                <input {...inputProps('nombre', { type: 'text', placeholder: 'Ej. Empanada de carne' })} />
              </Field>

              <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
                <Field id="precio" label="Precio (COP)" required error={errores.precio}>
                  <input {...inputProps('precio', { type: 'text', inputMode: 'numeric', placeholder: 'Ej. 4200', className: `${INPUT_CLS} border-[#E5E0D5] focus:border-[#C9A227]` })} />
                </Field>
                <Field id="dias_vencimiento" label="Días de vencimiento" required error={errores.dias_vencimiento}>
                  <input {...inputProps('dias_vencimiento', { type: 'text', inputMode: 'numeric', placeholder: 'Ej. 5' })} />
                </Field>
              </div>

              <Field id="descripcion" label="Descripción">
                <textarea
                  id="descripcion"
                  name="descripcion"
                  rows={3}
                  value={form.descripcion}
                  onChange={handleChange('descripcion')}
                  placeholder="Descripción corta para el detalle del producto..."
                  className={`${INPUT_CLS} border-[#E5E0D5] focus:border-[#C9A227]`}
                />
              </Field>

              <div className="flex items-center justify-between gap-4 rounded-2xl border border-[#E5E0D5] bg-[#FAF8F3] px-4 py-3.5">
                <div>
                  <p id="switch-disponible-label" className="text-sm font-medium text-[#1F1F1F]">Disponible para la venta</p>
                  <p className="mt-0.5 text-xs text-[#7C766A]">El producto aparecera activo en el catálogo.</p>
                </div>
                <button
                  type="button"
                  role="switch"
                  aria-checked={form.disponible}
                  aria-labelledby="switch-disponible-label"
                  onClick={() => setForm((prev) => ({ ...prev, disponible: !prev.disponible }))}
                  className={`relative inline-flex h-7 w-12 shrink-0 cursor-pointer items-center rounded-full transition-colors ${form.disponible ? 'bg-[#D4AF37]' : 'bg-[#D5CFC2]'}`}
                >
                  <span className={`inline-block h-5 w-5 transform rounded-full bg-white shadow-xs transition-transform ${form.disponible ? 'translate-x-6' : 'translate-x-1'}`} />
                </button>
              </div>
            </div>

            <div className="mt-8 flex flex-col-reverse gap-3 border-t border-[#E5E0D5] pt-5 sm:flex-row sm:justify-end">
              <Link to={esEdicion ? `/productos/${id}` : '/productos'} className="inline-flex min-h-[44px] items-center justify-center rounded-xl border border-[#E5E0D5] bg-white px-5 py-2.5 text-sm font-medium text-[#1F1F1F] hover:bg-[#FAF8F3]">
                Cancelar
              </Link>
              <button
                type="submit"
                disabled={meta.saving}
                className="inline-flex min-h-[44px] items-center justify-center gap-2 rounded-xl bg-[#D4AF37] px-5 py-2.5 text-sm font-semibold text-[#1F1F1F] hover:bg-[#C9A227] disabled:opacity-60"
              >
                {meta.saving ? <Loader2 className="h-4 w-4 animate-spin" aria-hidden="true" /> : <Check className="h-4 w-4" aria-hidden="true" />}
                {esEdicion ? 'Guardar cambios' : 'Crear producto'}
              </button>
            </div>
          </form>
        )}
      </div>
    </Layout>
  );
}