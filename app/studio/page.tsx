import { Studio } from "./studio";
import { lessons } from "../brand";
import { hostedDemoOnly } from "../api/teachmi/hosting";

export default async function StudioPage({ searchParams }: { searchParams: Promise<{ example?: string }> }) {
  const example = (await searchParams).example;
  return <Studio initial={lessons.find(lesson => lesson.id === example) ?? lessons[0]} demoOnly={hostedDemoOnly()}/>;
}
