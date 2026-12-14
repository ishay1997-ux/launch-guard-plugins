export async function handleWebhook(req: any) {
  const apiUrl = process.env.PUBLIC_API_URL;
  const secret = process.env.STRIPE_WEBHOOK_SECRET;
  const svc = process.env.SUPABASE_SERVICE_ROLE_KEY;
  try {
    console.log("handling", apiUrl, secret, svc);
  } catch (e) {}
  return { html: '<div />', dangerouslySetInnerHTML: { __html: req.body } };
}
