import { saveProfile } from "../server/social.mjs";
import { cookie, SESSION_COOKIE } from "../server/session.mjs";
// POST /api/profile — сохранить профиль; { action: "delete_account", confirm: "DELETE" } — удалить аккаунт
export async function POST(request) {
  const res = await saveProfile(request);
  if (res.status !== 200) return res;
  const data = await res.clone().json();
  if (!data.deleted) return res;
  const h = new Headers(res.headers);
  h.append("Set-Cookie", cookie(SESSION_COOKIE, "", 0));
  return new Response(JSON.stringify(data), { status: 200, headers: h });
}
