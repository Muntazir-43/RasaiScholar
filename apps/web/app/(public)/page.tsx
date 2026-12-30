import Image from "next/image";
import Link from "next/link";
import { ArrowRight, CirclePlay, GraduationCap, BookOpen, Feather } from "lucide-react";
import { Button } from "@/components/ui/button";
import { WorkflowDemo, JourneyMotion, Reveal } from "@/components/workflow-demo";
import { FeatureShowcase } from "@/components/feature-showcase";
import "@fontsource/instrument-serif/latin-400-italic.css";
import "./landing.css";

const destinations = [
  { country: "China", image: "china", route: "CSC & university scholarships", detail: "Check nomination requirements with your target university." },
  { country: "South Korea", image: "korea", route: "GKS & university awards", detail: "Compare embassy and university tracks with lab assistantships." },
  { country: "Japan", image: "japan", route: "MEXT & university funding", detail: "Check which recommendation route requires a supervisor’s letter." },
];

export default function Home() {
  return (
    <main id="main-content" tabIndex={-1} className="landing">
      <section className="lake-hero">
        <div aria-hidden className="landscape" />
        <div className="container-page">
          <p className="hero-label"><GraduationCap size={18} aria-hidden /> For Pakistani MS &amp; PhD applicants</p>
          <h1>Find the right professor <em>for your research.</em></h1>
          <p className="hero-intro">Discover professors who share your interests, check funding opportunities, and draft a personal email with AI.</p>
          <div className="hero-actions">
            <Button asChild><Link href="/get-started">Get started <ArrowRight aria-hidden /></Link></Button>
            <Button asChild variant="outline"><a href="#how-it-works"><CirclePlay aria-hidden /> How it works</a></Button>
          </div>
        </div>
      </section>

      <JourneyMotion>
        <section id="how-it-works" className="container-page chapter text-center" aria-labelledby="tour-title">
          <Reveal>
            <p className="kicker">How it works</p>
            <h2 id="tour-title">From your CV to <em>a first email.</em></h2>
          </Reveal>
          <WorkflowDemo />
        </section>

        <section id="features" className="border-y border-line bg-surface" aria-labelledby="features-title">
          <div className="container-page chapter">
            <Reveal>
              <p className="kicker">Inside the workspace</p>
              <h2 id="features-title">What makes a <em>good match?</em></h2>
            </Reveal>
            <FeatureShowcase />
          </div>
        </section>

        <section id="destinations" aria-labelledby="places-title" className="container-page chapter">
          <Reveal>
            <p className="kicker">Destinations</p>
            <h2 id="places-title">Where could you <em>study next?</em></h2>
          </Reveal>
          <div className="mt-9 grid gap-x-5 gap-y-9 md:grid-cols-3">
            {destinations.map(({country,image,route,detail}, index) => (
              <Reveal key={country} delay={index * 0.07}>
                <article className="campus">
                  <div className="campus-photo">
                    <Image alt={`Illustrative campus scene in ${country}`} src={`/destinations/${image}.webp`}
                      fill sizes="(max-width: 767px) 95vw, (max-width: 1256px) 32vw, 384px" className="object-cover" />
                    <h3>{country}</h3>
                  </div>
                  <p className="mt-5 font-semibold">{route}</p>
                  <p className="mt-1.5 max-w-[40ch] text-sm leading-relaxed text-muted">{detail}</p>
                </article>
              </Reveal>
            ))}
          </div>
          <p className="mt-8 flex gap-2 text-sm text-muted"><BookOpen className="mt-0.5 size-4 shrink-0" aria-hidden /> Illustrative campuses and scholarship routes. Check the current call for eligibility and availability.</p>
        </section>

        <section className="closing" aria-labelledby="final-cta">
          <Reveal>
            <Feather className="mx-auto mb-5 text-accent" size={30} aria-hidden />
            <h2 id="final-cta">Your hard work, <em>to the right professor.</em></h2>
            <p className="mx-auto mt-4 max-w-md text-muted">Try a sample CV and build your first shortlist. No account or upload needed for the preview.</p>
            <Button asChild className="mt-7"><Link href="/overview">Preview the workspace <ArrowRight aria-hidden /></Link></Button>
          </Reveal>
        </section>
      </JourneyMotion>
    </main>
  );
}
