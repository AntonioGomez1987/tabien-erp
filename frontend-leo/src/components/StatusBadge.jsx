{/*
 * @author Emerson Leonel Villacres Vallejo
 * @copyright 2026 Emerson Leonel Villacres Vallejo. Todos los derechos reservados.
 * Uso exclusivo para evaluación académica. Prohibido su uso comercial o redistribución.
 */}




const ESTILOS_ESTADO = {
    Activo: 'bg-[#ECF6EE] text-[#2E7D32] border-[#D6EAD9]',
    Disponible: 'bg-[#ECF6EE] text-[#2E7D32] border-[#D6EAD9]',
    Listo: 'bg-[#ECF6EE] text-[#2E7D32] border-[#D6EAD9]',
    'En proceso': 'bg-[#FDF3D7] text-[#9A6700] border-[#F3DF9F]',
    Vencido: 'bg-[#FDECEC] text-[#B93838] border-[#F6D0D0]',
    Inactivo: 'bg-[#F2EFE9] text-[#6E6A61] border-[#E5E0D5]',
    'No disponible': 'bg-[#F2EFE9] text-[#6E6A61] border-[#E5E0D5]',
};

export default function StatusBadge({ status }) {
    const clase =
        ESTILOS_ESTADO[status] || 'bg-[#F2EFE9] text-[#6E6A61] border-[#E5E0D5]';
    return (
        <span className={`inline-flex items-center justify-center runded-full border px-3 py-0.5 text-xs font-medium whitespace-nowrap ${clase}`}>
            {status}
        </span>
    )
}