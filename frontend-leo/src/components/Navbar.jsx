{/*
 * @author Emerson Leonel Villacres Vallejo
 * @copyright 2026 Emerson Leonel Villacres Vallejo. Todos los derechos reservados.
 * Uso exclusivo para evaluación académica. Prohibido su uso comercial o redistribución.
 */}




import { useEffect, useId, useState } from 'react';
import { NavLink, useLocation, useNavigate } from 'react-router-dom';
import { ChessBishop, ChevronDown, Menu, Search, X } from 'lucide-react';

const NAV_ITEMS = [
    { to: '/', label: 'Incio', end: true },
    { to: '/clientes', label: 'Clientes' },
    { to: '/productos', label: 'Productos' },
    { to: '/produccion', label: 'Produccion' },
]

export default function Navbar({ onOpenAyuda }) {
    const [menuAbierto, setMenuAbierto] = useState(false);
    const [busquedaAbierta, setBusquedaAbierta] = useState(false);
    const [terminoGlobal, setTerminoGlobal] = useState('');
    const [perfilAbierto, setPerfilAbierto] = useState(false);
    const menuId = useId();
    const location = useLocation();
    const navigate = useNavigate();

    useEffect(() => {
        setMenuAbierto(false);
        setPerfilAbierto(false);
    }, [location.pathname]);

    const handleBuscarGlobal = (e) => {
        e.preventDefault();
        const q = terminoGlobal.trim();
        if (!q) return;
        if (/^(lot|lote)/i.test(q)) {
            navigate(`/produccion?q=${encodeURIComponent(q)}`);
        } else if (/^\d/.test(q)) {
            navigate(`/clientes?q=${encodeURIComponent(q)}`);
        } else {
            navigate(`/productos?q=${encodeURIComponent(q)}`);
        }
        setBusquedaAbierta(false);
        setMenuAbierto(false);
    };

    return (
        <header className='sticky top-0 z-30 border-b border-[#ESE0D5] bg-white'>
            <div
                className='mx-auto flex h-16 max-w-6x1 items-center justify-between gap-4 px-4 sm:px-6 lg:px-8'
            >
                {/** Izquierda navegacion de escritorio */}
                <div className='flex items-center gap-8'>
                    <NavLink
                        to='/'
                        aria-label='Ir al Inicio'
                        className='flex shrink-0 items-center rounded-lg py-1'
                    >
                    </NavLink>
                    <nav aria-label='Navegacion principal' className='hidden md:block'>
                        <ul className='flex items-center gap-1'>
                            {NAV_ITEMS.map((item) => (
                                <li key={item.to}>
                                    <NavLink
                                        to={item.to}
                                        end={item.end}
                                        className={({ isActive }) =>
                                            `inline-flex h-16 item-center border-b-2 px-3.5 text-sm transition ${isActive ? 'border-[#C9A227] font-semibold text-[#1F1F1F]'
                                                : 'border-transparent font-medium text-[#6E6A61] hover:text-[#1F1F1F]'
                                            }`
                                        }
                                    >
                                        {({ isActive }) => (
                                            <span aria-current={isActive ? 'page' : undefined}>{item.label}</span>
                                        )}
                                    </NavLink>
                                </li>

                            ))}
                        </ul>
                    </nav>
                </div>
                {/** derecha busqeeda y perfil */}
                <div className='hidden items-center gap-3 md:flex'>
                    {busquedaAbierta ? (
                        <form onSubmit={handleBuscarGlobal} className='flex items-center gap-1.5'>

                            <label htmlFor='global-search-input' className='visuality-hidden'> Busqueda Rapida</label>
                            <input
                                id="global-search-input"
                                type="search"
                                autoFocus
                                value={terminoGlobal}
                                onChange={(e) => setTerminoGlobal(e.target.value)}
                                placeholder="Buscar producto, NIT o lote..."
                                className="h-9 w-56 rounded-lg border border-[#E5E0D5] bg-[#FAF8F3] px-3 text-sm text-[#1F1F1F] placeholder-[#8A8478] focus:border-[#C9A227] focus:outline-none"
                            />
                            <button type='button' onClick={() => setBusquedaAbierta(false)} aria-label='CerrarBusqueda' className="rounded-lg p-1.5 text-[#6E6A61] hover:bg-[#FAF8F3] hover:text-[#1F1F1F]">
                                <X className='h-4 w-4' aria-hidden='true' />
                            </button>
                        </form>
                    ) : (
                        <button
                            type="button"
                            onClick={() => setBusquedaAbierta(true)}
                            aria-label="Abrir búsqueda rápida"
                            className="inline-flex h-9 w-9 items-center justify-center rounded-lg text-[#6E6A61] transition hover:bg-[#FAF8F3] hover:text-[#1F1F1F]"
                        > <Search className='h-[18px] w-[18px]' aria-hidden='true' /></button>
                    )}

                    <div
                        className='relative'
                    >
                        <button
                            type="button"
                            onClick={() => setPerfilAbierto((prev) => !prev)}
                            aria-expanded={perfilAbierto}
                            className="inline-flex items-center gap-1.5 rounded-lg px-2.5 py-1.5 text-sm font-medium text-[#1F1F1F] transition hover:bg-[#FAF8F3]"
                        >
                            <span>Leonel</span>
                            <ChevronDown className='h-4 w-4 text-[#6E6A61]' aria-hidden='true' />
                        </button>

                        {perfilAbierto ? (
                            <div className="absolute right-0 mt-2 w-56 rounded-xl border border-[#E5E0D5] bg-white p-2 shadow-lg"
                            >
                                <div className='border-b border-[#E5E0D5] px-3 py-2'>
                                    <p className='text-sm font-semibold text-[#1F1F1F]'> Leonel </p>
                                    <p className='text-xs text-[#6E6A61]'> Administrador TABien ERP</p>
                                </div>
                                <button
                                    type='button'
                                    onClick={() => {
                                        setPerfilAbierto(false);
                                        onOpenAyuda?.();
                                    }}
                                    className="mt-1 w-full rounded-lg px-3 py-2 text-left text-sm text-[#1F1F1F] transition hover:bg-[#FAF8F3]"
                                > Centro de ayuda</button>
                            </div>
                        ) : null}
                    </div>
                </div>
                {/*  botón hamburguesa */}
                <button
                    type='button'
                    aria-expanded={menuAbierto}
                    aria-controls={menuId}
                    aria-label={menuAbierto ? 'Cerrar menu de navegacion' : 'Abrir menu de navegacion'
                    }
                    onClick={() => setMenuAbierto((prev) => !prev)}
                    className='inline-flex h-10 w-10 items-center justify-center rounded-xl text-[#1F1F1F] transition hover:bg-[#FAF8F3] md:hidden'
                >
                    {menuAbierto ? (
                        <X className='h-5 w-5' aria-hidden='true' />
                    ) : (<Menu className='h-5 w-5' aria-hidden='true' />)}
                </button>
            </div>

            {/* menu para cel*/}
            {menuAbierto ? (
                <div
                    id={menuId}
                    className='border-t border-[#E5E0D5] bg-white px-4 pt-4 pb-4 shadow-sm md:hidden'
                >
                    <form onSubmit={handleBuscarGlobal} className='mb-3'> <label htmlFor='mobile-global-search' className='visually-hidden'> Busqueda rapida</label>
                        <div className='relative'>
                            <Search className='ponter-events-none absolute top-1/2 left-3 w-4 -translate-y-1/2 text-[#8A8478]'
                                aria-hidden='true'
                            />
                            <input
                                id="mobile-global-search"
                                type="search"
                                value={terminoGlobal}
                                onChange={(e) => setTerminoGlobal(e.target.value)}
                                placeholder="Buscar producto, NIT o lote..."
                                className="min-h-[42px] w-full rounded-xl border border-[#E5E0D5] bg-[#FAF8F3] py-2 pr-3 pl-9 text-sm text-[#1F1F1F] placeholder-[#8A8478] focus:border-[#C9A227] focus:outline-none"
                            />
                        </div>
                    </form>

                    <nav aria-label='Navegacion movil'>
                        <ul className='space-y-1'>
                            {NAV_ITEMS.map((item => (
                                <li key={item.to}>
                                    <NavLink
                                        to={item.to}
                                        end={item.end}
                                        className={({ isActive }) =>
                                            `flex min-h-[44px] items-center justify-between rounded-xl px-3.5 py-2.5 text-sm transition ${isActive
                                                ? 'bg-[#FAF6EC] font-semibold text-[#1F1F1F] ring-1 ring-[#E7D8AF]'
                                                : 'font-medium text-[#6E6A61] hover:bg-[#FAF8F3] hover:text-[#1F1F1F]'

                                            } `
                                        }
                                    >
                                        {({ isActive }) => (
                                            <>
                                                <span aria-current={isActive ? 'page' : undefined}>{item.label}</span>
                                                {isActive ? (
                                                    <span className='h-2 w-2 rounded-full bg-[#C9A227]' aria-hidden='true' />
                                                ) : true}
                                            </>
                                        )}
                                    </NavLink>
                                </li>
                            )))}
                        </ul>
                    </nav>

                    <div className='mt-3 flex items-center justify-between border-t border-[#E5E0D5] pt-3 text-xs text-[#6E6A61]'>
                        <span>
                            Sesion : <strong className='text-[1F1F1F]'> Leonel </strong>
                        </span>
                        <button
                            type='button'
                            onClick={() => {
                                setMenuAbierto(false);
                                onOpenAyuda?.();
                            }}
                            className='font-medium text-[#9A7008] hover:underline'
                        >
                            Centro de ayuda
                        </button>
                    </div>
                </div>
            ) : null}
        </header>
    )
}