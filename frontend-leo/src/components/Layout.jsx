{/*
 * @author Emerson Leonel Villacres Vallejo
 * @copyright 2026 Emerson Leonel Villacres Vallejo. Todos los derechos reservados.
 * Uso exclusivo para evaluación académica. Prohibido su uso comercial o redistribución.
 */}




import { HelpCircle, Info, } from "lucide-react";
import { useState } from "react";
import Navbar from "./NavBar";
import AyudaModal from './AyudaModal';

export default function Layout({ children, isDemoMode = false }) {
    const [ayudaAbierta, setAyudaAbierta] = useState(false);

    return (
        <div className="flex min-h-dvh flex-col bg-[#FAF8F3] text-[#1F1F1F]">
            <Navbar onOpenAyuda={() => setAyudaAbierta(true)} />
            {isDemoMode ? (
                <div
                    role="status"
                    className="border-b border-[#EFE3C2] bg-[#FAF4E4] px-4 py-2 text-xs text-[#7D5B0A]"
                >
                    <div className="mx-auto flex max-w-6xl items-center gap-2 sm:px-2">
                        <Info className="h-3.5 w-3.5 shrink-0" aria-hidden="true" />
                        <span>
                            Modo local activo: el servidor fastapi no respondio, mostrando y guardando datos de demostracion en este navegador
                        </span>
                    </div>
                </div>
            ) : null}

            <main className="mx-auto w-full max-w-6xl flex-1 px-4 py-6 sm:px-6 sm:py-8 lg:px-8">
                {children}
            </main>
            <footer className="mt-auto border-t border-[#E5E0D5] bg-[#FAF8F3]">
                <div className="mx-auto flex max-w-6xl flex-wrap items-center justify-between gap-3 px-4 py-4 text-xs text-[#7C766A] sm:px-6 lg:px-8">
                    <span > TABien ERP version 1</ span>
                    <button
                        type="button"
                        onClick={() => setAyudaAbierta(true)}
                        className="inline-flex items-center gap-1.5 font-medium text-[#6E6A61] transition hover:text-[#1F1F1F]"
                    >
                        <span>Centro de ayuda</span>
                        <span
                            className="inline-flex h-5 w-5 items-center justify-center rounded-full border border-[#D9D2C5] bg-white text-[#6E6A61]"
                        ><HelpCircle className="h-3.5 w-3.5" aria-hidden='true' /></span>
                    </button>
                </div>
            </footer>

            <AyudaModal open={ayudaAbierta} onClose={() => setAyudaAbierta(false)}/>
        </div>
    )
}