import { useCallback, useEffect, useState } from 'react';

export const ROLL20_BRIDGE_VERSION = '1.1.0';
export const ROLL20_BRIDGE_ZIP_URL = '/t20-roll20-bridge.zip';
export const ROLL20_BRIDGE_FIREFOX_ZIP_URL = '/t20-roll20-bridge-firefox.zip';
export const ROLL20_BRIDGE_FIREFOX_AMO_URL = 'https://addons.mozilla.org/addon/t20-system-roll20-bridge/';

function compararVersoes(a: string, b: string): number {
    const pa = a.split('.').map((n) => parseInt(n, 10) || 0);
    const pb = b.split('.').map((n) => parseInt(n, 10) || 0);
    for (let i = 0; i < Math.max(pa.length, pb.length); i++) {
        const diff = (pa[i] || 0) - (pb[i] || 0);
        if (diff !== 0) return diff;
    }
    return 0;
}

export interface ResultadoEnvioRoll20 {
    ok: boolean;
    macros?: number;
    err?: string;
}

export function useRoll20Bridge() {
    const [versaoInstalada, setVersaoInstalada] = useState<string | null>(() => {
        if (typeof document === 'undefined') return null;
        return document.documentElement.dataset.t20BridgeVersion || null;
    });

    useEffect(() => {
        const onMessage = (event: MessageEvent) => {
            if (event.source !== window || !event.data) return;
            if (event.data.type === 'T20_BRIDGE_READY' && event.data.version) {
                setVersaoInstalada(String(event.data.version));
            }
        };
        window.addEventListener('message', onMessage);
        window.postMessage({ type: 'T20_BRIDGE_PING' }, '*');
        const timer = window.setTimeout(() => {
            const v = document.documentElement.dataset.t20BridgeVersion;
            if (v) setVersaoInstalada(v);
        }, 400);
        return () => {
            window.removeEventListener('message', onMessage);
            window.clearTimeout(timer);
        };
    }, []);

    const instalada = Boolean(versaoInstalada);
    const desatualizada = Boolean(
        versaoInstalada && compararVersoes(versaoInstalada, ROLL20_BRIDGE_VERSION) < 0,
    );

    const enviarFicha = useCallback((ficha: any): Promise<ResultadoEnvioRoll20> => {
        return new Promise((resolve) => {
            let resolvido = false;
            const finalizar = (res: ResultadoEnvioRoll20) => {
                if (resolvido) return;
                resolvido = true;
                window.removeEventListener('message', onResp);
                window.clearTimeout(timeout);
                resolve(res);
            };
            const onResp = (event: MessageEvent) => {
                if (event.source !== window || !event.data) return;
                if (event.data.type === 'T20_RESPOSTA_FICHA_ROLL20') {
                    finalizar({
                        ok: Boolean(event.data.ok),
                        macros: event.data.macros,
                        err: event.data.err,
                    });
                }
            };
            const timeout = window.setTimeout(() => {
                finalizar({
                    ok: false,
                    err: 'A extensão não respondeu. Verifique se está ativa e recarregue a página.',
                });
            }, 8000);
            window.addEventListener('message', onResp);
            window.postMessage({ type: 'T20_ENVIAR_FICHA_ROLL20', ficha }, '*');
        });
    }, []);

    const enviarAmeaca = useCallback((ameaca: any): Promise<ResultadoEnvioRoll20> => {
        return new Promise((resolve) => {
            let resolvido = false;
            const finalizar = (res: ResultadoEnvioRoll20) => {
                if (resolvido) return;
                resolvido = true;
                window.removeEventListener('message', onResp);
                window.clearTimeout(timeout);
                resolve(res);
            };
            const onResp = (event: MessageEvent) => {
                if (event.source !== window || !event.data) return;
                if (event.data.type === 'T20_RESPOSTA_ROLL20') {
                    finalizar({
                        ok: Boolean(event.data.ok),
                        err: event.data.err,
                    });
                }
            };
            const timeout = window.setTimeout(() => {
                finalizar({
                    ok: false,
                    err: 'A extensão não respondeu. Verifique se está ativa e recarregue a página.',
                });
            }, 8000);
            window.addEventListener('message', onResp);
            window.postMessage({ type: 'T20_ENVIAR_AMEACA_ROLL20', ameaca }, '*');
        });
    }, []);

    return {
        instalada,
        versaoInstalada,
        desatualizada,
        enviarFicha,
        enviarAmeaca,
    };
}
