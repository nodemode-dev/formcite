import { api } from './api';
import { detailApi } from './detail';
import { keyHeaders } from './window-key';

const enc = encodeURIComponent;

export const readerApi = {
  item: detailApi.item,
  fulltext: detailApi.fulltext,
  fetchPdf: detailApi.fetchPdf,
  openSystem: detailApi.openAttachment,
  fileUrl: (attachmentId: string): string => `/api/library/attachments/${enc(attachmentId)}/file`,
  fileHeaders: (): Record<string, string> => keyHeaders(),
  openUrl: (url: string) => api.post<{ url: string }>('/library/open-url', { url }),
};
