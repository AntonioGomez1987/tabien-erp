import { useState } from 'react';
import { AlertCircle, Loader2, X } from 'lucide-react';
import ModalDialog from './ModalDialog';
import { editarProduccion } from '../services/produccionApiService';

function fechaVista(fechaIso) {
  const [anio, mes, dia] = String(fechaIso || '').split('-');
  return anio && mes && dia ? `${dia}/${mes}/${anio}` : '';
}

export default function EditarProduccionModal({ produccion, onClose, onSuccess }) {
  const [orden, setOrden] = useState(produccion.orden || '');
  const [cantidad, setCantidad] = useState(String(produccion.cantidad));
  const [fecha, setFecha] = useState(fechaVista(produccion.fecha_fabricacion));
  const [error, setError] = useState('');
  const [guardando, setGuardando] = useState(false);

  async function guardar(event) {
    event.preventDefault();
    setError('');
    setGuardando(true);
    try {
      await editarProduccion(produccion.id, {
        orden: orden.trim(),
        cantidad: Number(cantidad),
        fecha_fabricacion: fecha.trim(),
      });
      await onSuccess();
      onClose();
    } catch (cause) {
      setError(cause.message || 'No se pudo editar la producción.');
    } finally {
      setGuardando(false);
    }
  }

  return (
    <ModalDialog open onClose={onClose} labelledBy="editar-produccion-title" maxWidthClass="max-w-lg">
      <form onSubmit={guardar} className="p-6 sm:p-7">
        <div className="flex items-start justify-between gap-4">
          <div>
            <p className="text-xs font-semibold tracking-wider text-[#9A7008] uppercase">Producción</p>
            <h2 id="editar-produccion-title" className="mt-1 text-xl font-bold text-[#1F1F1F]">
              Editar registro
            </h2>
            <p className="mt-1 text-sm text-[#6E6A61]">
              {produccion.codigo_producto} · {produccion.nombre_producto} · lote {produccion.lote}
            </p>
          </div>
          <button type="button" onClick={onClose} disabled={guardando} aria-label="Cerrar ventana">
            <X className="h-5 w-5" aria-hidden="true" />
          </button>
        </div>

        <div className="mt-5 space-y-4">
          <label className="block text-sm font-medium text-[#1F1F1F]">
            Orden
            <input
              value={orden}
              onChange={(event) => setOrden(event.target.value)}
              maxLength={40}
              className="erp-input mt-1.5 min-h-[44px] w-full rounded-xl border border-[#E5E0D5] px-3.5 py-2.5"
            />
          </label>
          <div className="grid gap-4 sm:grid-cols-2">
            <label className="block text-sm font-medium text-[#1F1F1F]">
              Cantidad
              <input
                type="number"
                min="1"
                step="1"
                required
                value={cantidad}
                onChange={(event) => setCantidad(event.target.value)}
                className="erp-input mt-1.5 min-h-[44px] w-full rounded-xl border border-[#E5E0D5] px-3.5 py-2.5"
              />
            </label>
            <label className="block text-sm font-medium text-[#1F1F1F]">
              Fabricación (DD/MM/AAAA)
              <input
                required
                pattern="[0-9]{2}/[0-9]{2}/[0-9]{4}"
                title="Usa el formato DD/MM/AAAA"
                value={fecha}
                onChange={(event) => setFecha(event.target.value)}
                className="erp-input mt-1.5 min-h-[44px] w-full rounded-xl border border-[#E5E0D5] px-3.5 py-2.5"
              />
            </label>
          </div>
          <p className="text-xs leading-relaxed text-[#6E6A61]">
            Producción e inventario se ajustan juntos. La API rechazará la edición si el lote tiene
            reservas o despachos asociados.
          </p>
          {error && (
            <div role="alert" className="flex gap-2 rounded-xl border border-[#F6D0D0] bg-[#FDECEC] p-3 text-sm text-[#B93838]">
              <AlertCircle className="h-4 w-4 shrink-0" aria-hidden="true" />
              <span>{error}</span>
            </div>
          )}
        </div>

        <div className="mt-6 flex justify-end gap-2 border-t border-[#E5E0D5] pt-4">
          <button
            type="button"
            onClick={onClose}
            disabled={guardando}
            className="min-h-[42px] rounded-xl border border-[#E5E0D5] px-4 text-sm font-medium disabled:opacity-50"
          >
            Cancelar
          </button>
          <button
            type="submit"
            disabled={guardando}
            className="inline-flex min-h-[42px] items-center gap-2 rounded-xl bg-[#D4AF37] px-4 text-sm font-semibold text-[#1F1F1F] disabled:opacity-50"
          >
            {guardando && <Loader2 className="h-4 w-4 animate-spin" aria-hidden="true" />}
            Guardar cambios
          </button>
        </div>
      </form>
    </ModalDialog>
  );
}
