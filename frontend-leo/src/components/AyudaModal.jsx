/**
 * @author Emerson Leonel Villacres Vallejo
 * @copyright 2026 Emerson Leonel Villacres Vallejo. Todos los derechos reservados.
 * Uso exclusivo para evaluación académica. Prohibido su uso comercial o redistribución.
 */

import { useId } from 'react';
import { HelpCircle, X } from 'lucide-react';
import ModalDialog from './ModalDialog';

export default function AyudaModal({ open, onClose }) {
  const titleId = useId();

  return (
    <ModalDialog open={open} onClose={onClose} labelledBy={titleId} maxWidthClass="max-w-lg">
      <div className="p-6">
        <div className="flex items-start justify-between gap-3">
          <div className="flex items-center gap-2.5">
            <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-[#F5ECD7] text-[#9A7008]">
              <HelpCircle className="h-5 w-5" aria-hidden="true" />
            </div>
            <div>
              <p className="text-[11px] font-semibold tracking-wider text-[#9A7008] uppercase">
                Centro de ayuda
              </p>
              <h1 id={titleId} className="text-lg font-semibold text-[#1F1F1F]">
                Guía rápida de TABien ERP
              </h1>
            </div>
          </div>
          <button
            type="button"
            onClick={onClose}
            aria-label="Cerrar ayuda"
            className="rounded-lg p-1.5 text-[#6E6A61] transition hover:bg-[#FAF8F3] hover:text-[#1F1F1F]"
          >
            <X className="h-5 w-5" aria-hidden="true" />
          </button>
        </div>

        <div className="mt-4 space-y-3 text-sm leading-relaxed text-[#4F4B43]">
          <div className="rounded-xl border border-[#E5E0D5] bg-[#FAF8F3] p-3.5">
            <p className="font-semibold text-[#1F1F1F]">Clientes y sedes</p>
            <p className="mt-1 text-xs text-[#6E6A61]">
              Registra clientes con NIT incluyendo dígito de verificación (ej. 901.845.230-1) y su
              sede inicial de entrega.
            </p>
          </div>
          <div className="rounded-xl border border-[#E5E0D5] bg-[#FAF8F3] p-3.5">
            <p className="font-semibold text-[#1F1F1F]">Catálogo de productos</p>
            <p className="mt-1 text-xs text-[#6E6A61]">
              Administra códigos (ej. EMP-001), precio en COP y días de vida útil para el cálculo
              automático de vencimientos.
            </p>
          </div>
          <div className="rounded-xl border border-[#E5E0D5] bg-[#FAF8F3] p-3.5">
            <p className="font-semibold text-[#1F1F1F]">Producción por lotes</p>
            <p className="mt-1 text-xs text-[#6E6A61]">
              Al registrar un lote, la fecha de vencimiento se calcula automáticamente sumando los
              días configurados en el producto a la fecha de fabricación.
            </p>
          </div>
        </div>

        <div className="mt-6 flex justify-end">
          <button
            type="button"
            autoFocus
            onClick={onClose}
            className="inline-flex min-h-[42px] items-center justify-center rounded-xl bg-[#D4AF37] px-5 py-2 text-sm font-semibold text-[#1F1F1F] transition hover:bg-[#C9A227]"
          >
            Entendido
          </button>
        </div>
      </div>
    </ModalDialog>
  );
}
