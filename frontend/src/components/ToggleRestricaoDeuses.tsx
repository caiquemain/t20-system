export const REGRA_DEUSES_LIVRES = 'deuses_sem_restricao_raca';

interface Props {
    ativo: boolean;
    onChange: (ativo: boolean) => void;
}

/** Regra de mesa: ignora a restrição de devoção por raça/classe. */
export function ToggleRestricaoDeuses({ ativo, onChange }: Props) {
    return (
        <label
            title="No livro, cada divindade só aceita certas raças/classes. Marque para liberar todas (regra de mesa)."
            style={{
                display: 'flex', alignItems: 'center', justifyContent: 'flex-start', gap: 10,
                margin: '8px 0', padding: '8px 12px', borderRadius: 8, cursor: 'pointer',
                width: '100%', boxSizing: 'border-box',
                background: ativo ? 'rgba(255,215,0,0.12)' : 'rgba(255,255,255,0.04)',
                border: ativo ? '1px solid #ffd700' : '1px solid #32385a',
                color: ativo ? '#ffd700' : '#cbd5e1',
                fontFamily: "'Inter Variable', system-ui, sans-serif",
                fontSize: '0.85rem', textTransform: 'none',
            }}
        >
            <input
                type="checkbox"
                checked={ativo}
                onChange={e => onChange(e.target.checked)}
                style={{ width: 16, height: 16, minWidth: 16, margin: 0, flex: '0 0 auto', accentColor: '#ffd700', cursor: 'pointer' }}
            />
            <span style={{ flex: 1, textAlign: 'left' }}>Remover restrição de divindades por raça/classe</span>
        </label>
    );
}
