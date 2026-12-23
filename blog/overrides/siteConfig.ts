import type { SiteConfig } from "@/types/siteConfig";
import type { DeepPartial } from "../withOverride";
import personalInfo from "./personalInfo";

export default {
	siteStartDate: "2026-12-23",
	navbar: {
		logo: { type: "icon", value: "cat", valueDark: "", alt: personalInfo.site.title + " 简笔猫" },
	},
	favicon: [{ src: "/favicon/cat.png", sizes: "512x512" }],
} satisfies DeepPartial<SiteConfig>;
