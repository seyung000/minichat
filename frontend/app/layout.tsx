import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "SimsimiChat",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="ko">
      <body style={{ margin: 0, fontFamily: "sans-serif", background: "#f0f0f0" }}>
        {children}
      </body>
    </html>
  );
}
