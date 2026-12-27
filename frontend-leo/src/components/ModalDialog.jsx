{/*
 * @author Emerson Leonel Villacres Vallejo
 * @copyright 2026 Emerson Leonel Villacres Vallejo. Todos los derechos reservados.
 * Uso exclusivo para evaluación académica. Prohibido su uso comercial o redistribución.
 */}



import { useEffect, useRef } from "react";

export default function ModalDialog({
    open,
    onClose,
    labelledBy,
    arialLabel,
    maxWidthClass = 'max-w-ig',
    children,
}) {
    const dialogRef = useRef(null);

    useEffect(() => {
        const dialog = dialogRef.current;
        if (!dialog) return;

        if (open && !dialog.open) {
            dialog.returnValue = '';
            dialog.showModal();
        } else if (!open && dialog.open) {
            dialog.close();
        }
    }, [open]);

    useEffect(() => {
        const dialog = dialogRef.current;
        if (!dialog) return;

        const handleClose = () => {
            dialog.returnValue = '';
            onClose?.();
        };

        dialog.addEventListener('close', handleClose);
        return () => dialog.removeEventListener('close', handleClose);
    }, [onClose]);

    useEffect(() => {
        const dialog = dialogRef.current;
        if (!dialog || 'closedBy' in HTMLDialogElement.prototype) return;

        const estaFuera = (e) => {
            const rect = dialog.getBoundingClientRect();
            return (
                e.clientX < rect.left ||
                e.clientX > rect.right ||
                e.clientY < rect.top ||
                e.clientY > rect.bottom
            );
        };

        let presionadoFuera = false;
        const onPointerDown = (e) => {
            presionadoFuera = estaFuera(e);
        };
        const onPointerUp = (e) => {
            if (presionadoFuera && estaFuera(e) && dialog.open) {
                dialog.close();
            }
            presionadoFuera = false;
        };

        dialog.addEventListener('pointerdown', onPointerDown);
        dialog.addEventListener('pointerup', onPointerUp);
        return () => {
            dialog.removeEventListener('pointerdown', onPointerDown);
            dialog.removeEventListener('pointerup', onPointerUp);
        };
    },);

    return (
        <dialog
            ref={dialogRef}
            closedby="any"
            aria-labelledby={labelledBy}
            aria-label={arialLabel}
            className={`w-full ${maxWidthClass} rounded-2x1 border border-[#E5E0D5] bg-white p-0 text-[#1F1F1F] shadow-2x1`}
        >
            {open ? children : null}
        </dialog>
    )

}