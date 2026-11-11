import { redirect } from "next/navigation";
import { Portada } from "@/components/sentinels/portada";
import { createSupabaseServerClient } from "@/lib/supabase/server";

// «/» (SP8-A31, design/pantallas/sp08 §7): con sesión iniciada se va a /inicio; sin sesión, la
// portada. getUser valida el token con Supabase (no confía solo en la cookie).
export default async function Home() {
  const supabase = await createSupabaseServerClient();
  const {
    data: { user },
  } = await supabase.auth.getUser();
  if (user) redirect("/inicio");
  return <Portada />;
}
