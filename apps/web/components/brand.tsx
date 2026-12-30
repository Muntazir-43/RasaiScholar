import Image from "next/image";
import Link from "next/link";

export function Brand({ reverse = false }: { reverse?: boolean }) {
  return (
    <Link href="/" className="inline-flex min-h-11 shrink-0 items-center rounded-sm" aria-label="RasaiScholar home">
      {!reverse && <Image src="/brand/wordmark.webp" alt="" width={151} height={48}
        unoptimized className="brand-light h-10 w-auto object-contain sm:h-11" />}
      <Image src="/brand/wordmark-reverse.webp" alt="" width={139} height={48}
        unoptimized className={reverse ? "h-10 w-auto object-contain sm:h-11" : "brand-dark h-10 w-auto object-contain sm:h-11"} />
    </Link>
  );
}
