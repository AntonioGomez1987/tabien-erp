{/*
 * @author Emerson Leonel Villacres Vallejo
 * @copyright 2026 Emerson Leonel Villacres Vallejo. Todos los derechos reservados.
 * Uso exclusivo para evaluación académica. Prohibido su uso comercial o redistribución.
 */}




import { useEffect, useId, useRef, useState } from 'react';
import { Link, useNavigate, useParams } from 'react-router-dom';
import { AlertTriangle, Check, Loader2, Trash2 } from 'lucide-react';
import Layout from '../components/Layout';
import ConfirmModal from '../components/ConfirmModal';
import { actualizarCliente, crearCliente, eliminarCliente, obtenerCliente } from '../services/clientesService';
import { validarCorreo, validarNitConDigito } from '../utils/formatters';

const CIUDADES = ['Medellín', 'Envigado', 'Itagüí', 'Sabaneta', 'Bello', 'Rionegro', 'Bogotá', 'Cali', 'Barranquilla'];
const INPUT_CLS = 'erp-input min-h-[44px] w-full rounded-xl border bg-white px-3.5 py-2.5 text-sm text-[#1F1F1F] transition focus:outline-none';
const INICIAL = {
    razon_social: '', nit: '', telefono: '', correo: '', nombre_contacto: '',
    ciudad: 'Medellín', estado: 'Activo', sede_nombre: 'Sede principal', sede_direccion: '',
};

const CAMPOS = Object.keys(INICIAL).filter((k) => k !== 'estado');

const REGLAS = {
    razon_social: (v) => (!v ? 'La razón social es obligatoria.' : ''),
    nit: (v) => (!v ? 'El NIT es obligatorio.' : !validarNitConDigito(v) ? 'El NIT debe incluir el dígito de verificación' : ''),
    telefono: (v) => (!v ? 'El teléfono es obligatorio.' : ''),
    correo: (v) => (!v ? 'El correo electrónico es obligatorio.' : !validarCorreo(v) ? 'Ingresa un correo electrónico válido.' : ''),
    nombre_contacto: (v) => (!v ? 'El nombre de contacto es obligatorio.' : ''),
    ciudad: (v) => (!v ? 'Selecciona la ciudad de la sede inicial.' : ''),
    sede_nombre: (v) => (!v ? 'El nombre de la sede es obligatorio.' : ''),
    sede_direccion: (v) => (!v ? 'La dirección de la sede es obligatoria.' : ''),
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
                    <AlertTriangle className="h-3.5 w-3.5 shrink-0" aria-hidden="true" />
                    <span>{error}</span>
                </p>
            )}
        </div>
    );
}

export default function ClientesFormPage() {
    const { id } = useParams();
    const esEdicion = Boolean(id);
    const navigate = useNavigate();
    const formRef = useRef(null);
    const headingId = useId();

    const [form, setForm] = useState(INICIAL);
    const [sedesExtra, setSedesExtra] = useState([]);
    const [meta, setMeta] = useState({ loading: esEdicion, isDemo: false, saving: false, error: '' });
    const [tocados, setTocados] = useState({});
    const [errores, setErrores] = useState({});
    const [elim, setElim] = useState({ open: false, loading: false, error: '' });

    useEffect(() => {
        if (!esEdicion) return;
        let activo = true;
        (async () => {
            setMeta((m) => ({ ...m, loading: true, error: '' }));
            try {
                const { item: c, isDemoMode } = await obtenerCliente(id);
                if (!activo) return;
                const sede0 = c.sedes?.[0] || { nombre: 'Sede principal', direccion: '' };
                setForm({
                    razon_social: c.razon_social || '', nit: c.nit || '', telefono: c.telefono || '',
                    correo: c.correo || '', nombre_contacto: c.nombre_contacto || '',
                    ciudad: c.ciudad || 'Medellín', estado: c.estado || 'Activo',
                    sede_nombre: sede0.nombre || 'Sede principal', sede_direccion: sede0.direccion || '',
                });
                setSedesExtra(c.sedes?.slice(1) || []);
                setMeta({ loading: false, isDemo: isDemoMode, saving: false, error: '' });
            } catch (err) {
                if (activo) setMeta((m) => ({ ...m, loading: false, error: err.message || 'No se pudo cargar el cliente' }))
            }
        })();
        return () => { activo = false };
    }, [esEdicion, id]);
    const validarCampo = (campo, vals) => REGLAS[campo]?.(String(vals[campo] ?? '').trim()) || '';

    const handleChange = (campo) => (e) => {
        const next = { ...form, [campo]: e.target.value };
        setForm(next);
        if (tocados[campo] || errores[campo]) {
            setErrores((prev) => ({ ...prev, [campo]: validarCampo(campo, next) }));
        }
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
            CAMPOS.map((c) => [c, validarCampo(c, form)]).filter(([, msg]) => msg)
        );
        setTocados(Object.fromEntries(CAMPOS.map((c) => [c, true])));
        setErrores(nextErrores)

        const primero = Object.keys(nextErrores)[0];
        if (primero) return formRef.current?.querySelector(`[name='${primero}']`)?.focus();

        setMeta((m) => ({ ...m, saving: true }));
        try {
            const payload = {
                ...INICIAL,
                razon_social: form.razon_social, nit: form.nit, telefono: form.telefono,
                correo: form.correo, nombre_contacto: form.nombre_contacto,
                ciudad: form.ciudad, estado: form.estado,
                sedes: [{ nombre: form.sede_nombre, direccion: form.sede_direccion, telefono: form.telefono }, ...sedesExtra],
            };
            esEdicion ? await actualizarCliente(id, payload) : await crearCliente(payload);
            navigate('/clientes');
        } catch (err) {
            setMeta((m) => ({ ...m, saving: false, error: err.message || 'No se pudo guardar el cliente' }));
        }
    };

    const handleEliminar = async () => {
        setElim((s) => ({ ...s, loading: true, error: '' }));
        try {
            await eliminarCliente(id);
            navigate('/clientes');
        } catch (err) {
            setElim((s) => ({ ...s, loading: false, error: err.message || 'No se pudo eliminar el cliente' }));
        }
    };
    return (
        <Layout isDemoMode={meta.isDemo}>
            <header className="flex flex-wrap items-center justify-between gap-4 border-b border-[#E5E0D5] pb-5">
                <div>
                    <p className="text-xs font-medium text-[#7C766A]">
                        <Link to="/clientes" className="hover:underline">Clientes</Link> / {esEdicion ? 'Editar' : 'Nuevo cliente'}
                    </p>
                    <h1 className="mt-1 text-2xl font-bold tracking-tight text-[#1F1F1F] sm:text-3xl">
                        {esEdicion ? 'Editar cliente' : 'Nuevo cliente'}
                    </h1>
                </div>
                <div className="flex items-center gap-3">
                    {esEdicion && (
                        <button
                            type="button"
                            onClick={() => setElim({ open: true, loading: false, error: '' })}
                            className="inline-flex min-h-[40px] items-center gap-1.5 rounded-xl border border-[#F2D5D5] bg-white px-3.5 py-2 text-xs font-medium text-[#B93838] hover:bg-[#FDECEC]"
                        >
                            <Trash2 className="h-3.5 w-3.5" aria-hidden="true" /> Eliminar
                        </button>
                    )}
                    <Link to="/clientes" className="text-sm font-medium text-[#6E6A61] hover:text-[#1F1F1F]">Cancelar</Link>
                </div>
            </header>

            <div className="mx-auto mt-6 max-w-3xl rounded-2xl border border-[#E5E0D5] bg-white p-5 sm:p-8">
                {meta.loading ? (
                    <p className="py-12 text-center text-sm text-[#6E6A61]">Cargando información del cliente...</p>
                ) : (
                    <form ref={formRef} onSubmit={handleSubmit} aria-labelledby={headingId} noValidate>
                        <h2 id={headingId} className="text-base font-semibold text-[#1F1F1F]">Información del cliente</h2>
                        <p className="mt-1 text-xs text-[#7C766A]">Ingresa los datos fiscales y de contacto. Los campos con * son obligatorios.</p>

                        {meta.error && (
                            <div role="alert" className="mt-4 flex items-center gap-2 rounded-xl border border-[#F6D0D0] bg-[#FDECEC] px-4 py-3 text-sm text-[#B93838]">
                                <AlertTriangle className="h-4 w-4 shrink-0" aria-hidden="true" /> {meta.error}
                            </div>
                        )}

                        <div className="mt-6 grid grid-cols-1 gap-x-5 gap-y-4 sm:grid-cols-2">
                            <Field id="razon_social" label="Razón social" required error={errores.razon_social}>
                                <input {...inputProps('razon_social', { type: 'text', placeholder: 'Ej. Distribuciones El Portal S.A.S.' })} />
                            </Field>
                            <Field id="nit" label="NIT" required error={errores.nit}>
                                <input {...inputProps('nit', { type: 'text', spellCheck: false, placeholder: 'Ej. 901.845.230-1' })} />
                            </Field>
                            <Field id="telefono" label="Teléfono" required error={errores.telefono}>
                                <input {...inputProps('telefono', { type: 'tel', autoComplete: 'tel', placeholder: '+57 300 000 0000' })} />
                            </Field>
                            <Field id="correo" label="Correo electrónico" required error={errores.correo}>
                                <input {...inputProps('correo', { type: 'email', autoComplete: 'email', spellCheck: false, placeholder: 'compras@elportal.co' })} />
                            </Field>
                            <Field id="nombre_contacto" label="Nombre de contacto" required error={errores.nombre_contacto}>
                                <input {...inputProps('nombre_contacto', { type: 'text', autoComplete: 'name', placeholder: 'Ej. Laura Restrepo' })} />
                            </Field>
                            <Field id="ciudad" label="Ciudad de la sede inicial" required error={errores.ciudad}>
                                <select {...inputProps('ciudad')}>
                                    {CIUDADES.map((c) => <option key={c} value={c}>{c}</option>)}
                                </select>
                            </Field>
                        </div>

                        <div className="mt-7 border-t border-[#E5E0D5] pt-6">
                            <div className="flex flex-wrap items-center justify-between gap-2">
                                <div>
                                    <h3 className="text-sm font-semibold text-[#1F1F1F]">Sede inicial</h3>
                                    <p className="mt-0.5 text-xs text-[#7C766A]">Podrás consultar las sedes después de crear el cliente.</p>
                                </div>
                                {esEdicion && (
                                    <label className="flex items-center gap-2 text-xs font-medium text-[#6E6A61]">
                                        Estado:
                                        <select
                                            name="estado"
                                            value={form.estado}
                                            onChange={(e) => setForm((p) => ({ ...p, estado: e.target.value }))}
                                            className="rounded-lg border border-[#E5E0D5] bg-[#FAF8F3] px-2.5 py-1 text-xs font-medium text-[#1F1F1F]"
                                        >
                                            <option value="Activo">Activo</option>
                                            <option value="Inactivo">Inactivo</option>
                                        </select>
                                    </label>
                                )}
                            </div>

                            <div className="mt-4 grid grid-cols-1 gap-x-5 gap-y-4 sm:grid-cols-2">
                                <Field id="sede_nombre" label="Nombre de la sede" required error={errores.sede_nombre}>
                                    <input {...inputProps('sede_nombre', { type: 'text', placeholder: 'Sede principal' })} />
                                </Field>
                                <Field id="sede_direccion" label="Dirección" required error={errores.sede_direccion}>
                                    <input {...inputProps('sede_direccion', { type: 'text', autoComplete: 'street-address', placeholder: 'Calle, número y barrio' })} />
                                </Field>
                            </div>
                        </div>

                        <div className="mt-8 flex flex-col-reverse gap-3 border-t border-[#E5E0D5] pt-5 sm:flex-row sm:justify-end">
                            <Link to="/clientes" className="inline-flex min-h-[44px] items-center justify-center rounded-xl border border-[#E5E0D5] bg-white px-5 py-2.5 text-sm font-medium text-[#1F1F1F] hover:bg-[#FAF8F3]">
                                Cancelar
                            </Link>
                            <button
                                type="submit"
                                disabled={meta.saving}
                                className="inline-flex min-h-[44px] items-center justify-center gap-2 rounded-xl bg-[#D4AF37] px-5 py-2.5 text-sm font-semibold text-[#1F1F1F] hover:bg-[#C9A227] disabled:opacity-60"
                            >
                                {meta.saving ? <Loader2 className="h-4 w-4 animate-spin" aria-hidden="true" /> : <Check className="h-4 w-4" aria-hidden="true" />}
                                {esEdicion ? 'Guardar cambios' : 'Crear cliente'}
                            </button>
                        </div>
                    </form>
                )}
            </div>
            <ConfirmModal
                open={elim.open}
                onClose={() => setElim((s) => ({ ...s, open: false }))}
                onConfirm={handleEliminar}
                titulo='Eliminar cliente'
                mensaje={`¿Seguro que deseas eliminar a "${form.razon_social}"? Si tiene historial asociado en el ERP, el sistema impedirá borrarlo`}
                textoConfirmar='Si, eliminar'
                cargando={elim.loading}
                error={elim.error}
            />
        </Layout>
    );
}