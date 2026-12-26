{/*
 * @author Emerson Leonel Villacres Vallejo
 * @copyright 2026 Emerson Leonel Villacres Vallejo. Todos los derechos reservados.
 * Uso exclusivo para evaluación académica. Prohibido su uso comercial o redistribución.
 */}




import { useId } from 'react';
import { AlertTriangle, AlignVerticalDistributeCenter, Loader2 } from 'lucide-react';
import ModalDialog from './ModalDialog';

export default function ConfirmModal({
    open,
    onClose,
    onConfirm,
    titulo = 'Confirmar eliminación',
    mensaje,
    textoConfirmar = 'Eliminar',
    cargando = false,
    error = '',
}) {
    const titleId = useId();

    return (
        <ModalDialog open={open} onClose={onClose} labelledBy={titleId} maxWidthClass='max-w-md'>
            <div className='p-6'>
                <div className='flex items-start gap-3'>
                    <div className='flex h-10 w-10 shrink-0 items-center rounded-x1 bg-[#FDECEC] text[#B93838]'>
                        <AlertTriangle className='h-5 w-5 aria-hidden=true' />
                    </div>
                    <div className='min-w-0 flex-1'>
                        <h1 id={tilteId} className='text-lg font-semibold text-[#1F1F1F]'>
                            {titulo}
                        </h1>
                        <p className='mt-1.5 text-sm leading-relaxed text-[#6E6A61]'>{mensaje}</p>
                    </div>
                </div>
                {
                    error ? (
                        <div
                            role='alert'
                            className='mt-4 rounded-x1 border border-[#F6D0D0] bg-[#FDECEC] px-3.5 py-2.5 text-sm text-[#B93838]'
                        >
                            {error}
                        </div>
                    ) : null
                }

                <div className="mt-6 flex flex-col-reverse gap-2 sm:flex-row sm:justify-end">
                    <button
                        type="button"
                        autoFocus
                        disabled={cargando}
                        onClick={onClose}
                        className="inline-flex min-h-[42px] items-center justify-center rounded-xl border border-[#E5E0D5] bg-white px-4 py-2 text-sm font-medium text-[#1F1F1F] transition hover:bg-[#FAF8F3] disabled:opacity-60"
                    >
                        Cancelar
                    </button>
                    <button
                        type="button"
                        disabled={cargando}
                        onClick={onConfirm}
                        className="inline-flex min-h-[42px] items-center justify-center gap-2 rounded-xl bg-[#B93838] px-4 py-2 text-sm font-medium text-white transition hover:bg-[#9E2E2E] disabled:opacity-60"
                    >
                        {cargando ? <Loader2 className="h-4 w-4 animate-spin" aria-hidden="true" /> : null}
                        {textoConfirmar}
                    </button>
                </div>
            </div>
        </ModalDialog>
    )
}