import type { Metadata } from 'next';
import { Inter } from 'next/font/google';
import './globals.css';

const inter = Inter({ subsets: ['latin'] });

export const metadata: Metadata = {
  title: 'IBM BOB — AI Software Logic Intelligence Engine',
  description:
    'Production-grade AI-powered Software Logic Intelligence and QA Analysis Platform. Analyze repository structure, detect languages, map dependencies, and generate intelligent test insights.',
  keywords: ['code analysis', 'AI', 'software intelligence', 'QA', 'repository analysis'],
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" className="dark">
      <body className={`${inter.className} bg-gray-950 text-gray-100 antialiased`}>
        {children}
      </body>
    </html>
  );
}
