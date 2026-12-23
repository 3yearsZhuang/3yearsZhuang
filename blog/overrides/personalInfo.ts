import type { PersonalInfoConfig } from "@/types/personalInfoConfig";

export default {
	memos: { username: "" },
	music: { neteasePlaylistId: "18288086596" },
	sponsor: { alipayImage: "", wechatImage: "", kofi: "", afdian: "" },
	accounts: { bilibiliUid: "", bangumiUserId: "" },
	site: {
		title: "3yearsZhuang",
		subtitle: "庄某三岁的博客",
		url: "https://3yearszhuang.github.io",
		blogUrl: "https://3yearszhuang.github.io/3yearsZhuang/",
		description: "庄某三岁的个人博客，写开发、算法和日常。",
		lang: "zh_CN",
	},
	profile: {
		name: "庄某三岁",
		bio: "与其远望星空，不如让自己也成为其中的一颗星。",
		avatar: "",
		email: "",
	},
	social: {
		github: "https://github.com/3yearsZhuang",
		githubUsername: "3yearsZhuang",
		qq: "",
		qqGroup: "",
	},
} satisfies PersonalInfoConfig;
