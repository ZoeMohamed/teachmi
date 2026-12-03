import type { Metadata } from "next";
import "@fontsource-variable/manrope";
import "@fontsource-variable/inter";
import "@fontsource-variable/jetbrains-mono";
import "./style.css";

export const metadata: Metadata = {
  title: "Teachmi — Make the abstract visible.",
  description: "Turn complex STEM concepts into customizable visual lessons.",
};

export default function Layout({ children }: { children: React.ReactNode }) {
  return <html lang="en"><body>{children}</body></html>;
}
