import type { Metadata } from "next";
import "./globals.css";
export const metadata: Metadata = { title: "IVTECH AUTOTUBE", description: "Autonomous YouTube Shorts production control center" };
export default function RootLayout({children}:{children:React.ReactNode}) { return <html lang="en"><body>{children}</body></html>; }
