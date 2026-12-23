import type { MusicPlayerConfig } from "@/types/musicConfig";
import type { DeepPartial } from "../withOverride";

export default {
	enable: true,
	mode: "hybrid",
	showInNavbar: true,
	showInSidebar: true,
	showLyrics: true,
	meting: { server: "netease", type: "playlist", vipResolvers: [] },
} satisfies DeepPartial<MusicPlayerConfig>;
