import type { Metadata } from "next";
import "./globals.css";
export const metadata: Metadata = {
  title: "AUTOTUBE — Studio Produksi",
  description: "Ruang kerja produksi YouTube Shorts IVTECH",
};
export default function RootLayout({children}:{children:React.ReactNode}) {
  return <html lang="id"><body>{children}</body></html>;
}
