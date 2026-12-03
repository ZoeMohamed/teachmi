export function hostedDemoOnly() {
  return process.env.VERCEL === "1" && !process.env.TEACHMI_BACKEND_URL;
}
