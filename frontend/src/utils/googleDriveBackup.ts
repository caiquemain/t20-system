import type { T20BackupV1 } from './backupService';
import { marcarBackupRealizado } from './backupService';

const DRIVE_SCOPE = 'https://www.googleapis.com/auth/drive.file';
const DRIVE_FOLDER_NAME = 'T20 System Backups';
const MAX_DRIVE_BACKUPS = 5;
const GIS_SCRIPT_URL = 'https://accounts.google.com/gsi/client';

export interface DriveBackupFile {
    id: string;
    name: string;
    modifiedTime: string;
    size?: string;
}

declare global {
    interface Window {
        google?: {
            accounts?: {
                oauth2?: {
                    initTokenClient: (config: {
                        client_id: string;
                        scope: string;
                        callback: (response: {
                            access_token?: string;
                            expires_in?: number;
                            error?: string;
                            error_description?: string;
                        }) => void;
                    }) => {
                        requestAccessToken: (overrideConfig?: { prompt?: string }) => void;
                    };
                };
            };
        };
    }
}

let cachedToken: string | null = null;
let cachedTokenExp = 0;
let gisLoadPromise: Promise<void> | null = null;

export function getGoogleClientId(): string {
    return (import.meta.env.VITE_GOOGLE_CLIENT_ID || '').trim();
}

export function isGoogleDriveConfigurado(): boolean {
    return getGoogleClientId().length > 0;
}

export function temSessaoDriveAtiva(): boolean {
    return Boolean(cachedToken && Date.now() < cachedTokenExp);
}

export function desconectarGoogleDrive(): void {
    cachedToken = null;
    cachedTokenExp = 0;
}

function carregarScriptGIS(): Promise<void> {
    if (window.google?.accounts?.oauth2) {
        return Promise.resolve();
    }
    if (gisLoadPromise) return gisLoadPromise;

    gisLoadPromise = new Promise<void>((resolve, reject) => {
        const existente = document.querySelector(`script[src="${GIS_SCRIPT_URL}"]`) as HTMLScriptElement | null;
        if (existente) {
            existente.addEventListener('load', () => resolve(), { once: true });
            existente.addEventListener('error', () => reject(new Error('Falha ao carregar Google Identity Services.')), { once: true });
            return;
        }
        const script = document.createElement('script');
        script.src = GIS_SCRIPT_URL;
        script.async = true;
        script.defer = true;
        script.onload = () => resolve();
        script.onerror = () => {
            gisLoadPromise = null;
            reject(new Error('Falha ao carregar o SDK do Google Drive. Verifique sua conexão.'));
        };
        document.head.appendChild(script);
    });

    return gisLoadPromise;
}

export async function autenticarGoogleDrive(forcarNovoConsentimento = false): Promise<string> {
    const clientId = getGoogleClientId();
    if (!clientId) {
        throw new Error('VITE_GOOGLE_CLIENT_ID não está configurado neste ambiente.');
    }

    if (!forcarNovoConsentimento && cachedToken && Date.now() < cachedTokenExp) {
        return cachedToken;
    }

    await carregarScriptGIS();

    if (!window.google?.accounts?.oauth2) {
        throw new Error('Biblioteca de autenticação do Google indisponível.');
    }

    return new Promise<string>((resolve, reject) => {
        const client = window.google!.accounts!.oauth2!.initTokenClient({
            client_id: clientId,
            scope: DRIVE_SCOPE,
            callback: response => {
                if (response.error || !response.access_token) {
                    reject(new Error(response.error_description || response.error || 'Autenticação cancelada.'));
                    return;
                }
                cachedToken = response.access_token;
                const expMs = ((response.expires_in || 3600) - 60) * 1000;
                cachedTokenExp = Date.now() + Math.max(expMs, 60_000);
                resolve(response.access_token);
            },
        });
        client.requestAccessToken({ prompt: forcarNovoConsentimento ? 'consent' : '' });
    });
}

async function driveFetch(url: string, token: string, init?: RequestInit): Promise<Response> {
    const res = await fetch(url, {
        ...init,
        headers: {
            Authorization: `Bearer ${token}`,
            ...(init?.headers || {}),
        },
    });
    if (res.status === 401) {
        desconectarGoogleDrive();
        throw new Error('Sessão do Google Drive expirada. Conecte novamente.');
    }
    if (!res.ok) {
        const errText = await res.text().catch(() => '');
        throw new Error(`Erro na API do Google Drive (${res.status}): ${errText || res.statusText}`);
    }
    return res;
}

export async function obterOuCriarPastaBackup(token: string): Promise<string> {
    const query = encodeURIComponent(
        `mimeType='application/vnd.google-apps.folder' and name='${DRIVE_FOLDER_NAME}' and trashed=false`
    );
    const listRes = await driveFetch(
        `https://www.googleapis.com/drive/v3/files?q=${query}&fields=files(id,name)&pageSize=5`,
        token
    );
    const listJson = await listRes.json();
    if (Array.isArray(listJson.files) && listJson.files.length > 0) {
        return listJson.files[0].id as string;
    }

    const createRes = await driveFetch('https://www.googleapis.com/drive/v3/files?fields=id,name', token, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
            name: DRIVE_FOLDER_NAME,
            mimeType: 'application/vnd.google-apps.folder',
        }),
    });
    const created = await createRes.json();
    return created.id as string;
}

export async function listarBackupsNoDrive(token: string): Promise<DriveBackupFile[]> {
    const folderId = await obterOuCriarPastaBackup(token);
    const query = encodeURIComponent(
        `'${folderId}' in parents and mimeType='application/json' and trashed=false`
    );
    const res = await driveFetch(
        `https://www.googleapis.com/drive/v3/files?q=${query}&orderBy=modifiedTime desc&fields=files(id,name,modifiedTime,size)&pageSize=20`,
        token
    );
    const json = await res.json();
    const files: DriveBackupFile[] = Array.isArray(json.files) ? json.files : [];
    return files.slice(0, MAX_DRIVE_BACKUPS);
}

async function rotacionarBackupsDrive(token: string, folderId: string): Promise<void> {
    const query = encodeURIComponent(
        `'${folderId}' in parents and mimeType='application/json' and trashed=false`
    );
    const res = await driveFetch(
        `https://www.googleapis.com/drive/v3/files?q=${query}&orderBy=modifiedTime desc&fields=files(id,name,modifiedTime)&pageSize=50`,
        token
    );
    const json = await res.json();
    const files: DriveBackupFile[] = Array.isArray(json.files) ? json.files : [];
    const excedentes = files.slice(MAX_DRIVE_BACKUPS);
    for (const file of excedentes) {
        await driveFetch(`https://www.googleapis.com/drive/v3/files/${file.id}`, token, {
            method: 'DELETE',
        }).catch(() => {});
    }
}

export async function salvarBackupNoDrive(
    token: string,
    pacote: T20BackupV1
): Promise<{ file: DriveBackupFile; listaAtualizada: DriveBackupFile[] }> {
    const folderId = await obterOuCriarPastaBackup(token);
    const d = new Date();
    const pad = (n: number) => String(n).padStart(2, '0');
    const name = `t20-backup-${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}_${pad(d.getHours())}-${pad(d.getMinutes())}.json`;

    const metadata = {
        name,
        mimeType: 'application/json',
        parents: [folderId],
    };

    const boundary = `t20_backup_${Date.now()}`;
    const body =
        `--${boundary}\r\n` +
        `Content-Type: application/json; charset=UTF-8\r\n\r\n` +
        `${JSON.stringify(metadata)}\r\n` +
        `--${boundary}\r\n` +
        `Content-Type: application/json\r\n\r\n` +
        `${JSON.stringify(pacote)}\r\n` +
        `--${boundary}--`;

    const uploadRes = await driveFetch(
        'https://www.googleapis.com/upload/drive/v3/files?uploadType=multipart&fields=id,name,modifiedTime,size',
        token,
        {
            method: 'POST',
            headers: { 'Content-Type': `multipart/related; boundary=${boundary}` },
            body,
        }
    );

    const file = (await uploadRes.json()) as DriveBackupFile;
    await rotacionarBackupsDrive(token, folderId);
    const listaAtualizada = await listarBackupsNoDrive(token);
    marcarBackupRealizado();
    return { file, listaAtualizada };
}

export async function baixarBackupDoDrive(token: string, fileId: string): Promise<unknown> {
    const res = await driveFetch(
        `https://www.googleapis.com/drive/v3/files/${fileId}?alt=media`,
        token
    );
    return res.json();
}
