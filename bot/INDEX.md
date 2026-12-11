# Bot module index

The legacy bot has been split into ordered feature modules. `bot/loader.py` executes them in one shared namespace to preserve the original cross-feature handlers and globals.

## 00_core.py — Core imports, storage, identity and permission checks

`Thread`, `token`, `owner_id`, `sudo_id`, `hmshelp`, `get_bot_name`, `PostgresRedisClient`, `r`, `ytdb`, `sounddb`, `wsdb`, `chats_db`, `app`, `_jk_anon_err`, `_jk_orig_on_message`, `_jk_safe_on_message`, `cssworker_url`, `jk_is_assist`, `_jk_guard_assist_methods`, `jk_assist_never_banned`, `jk_open_perms_async`, `get_rank`, `admin_pls`, `mod_pls`, `owner_pls`, `gowner_pls`, `dev_pls`, `dev2_pls`, `devp_pls`, `pre_pls`, `get_devs_br`, `_JK_DEVGRP_LOG`, `_JK_DEVGRP_ALERT`, `jk_dev_group_id`, `_jk_devgrp_log`, `jk_dev_notify`, `jk_dev_notify_async`, `jk_dev_alert`, `isLockCommand`

## 01_data.py — Static language, country and reference data

`persianInformation`, `memes_eg`, `memes_ae`, `memes_sa`, `memes_sy`, `memes_us`, `memes_iq`, `TheHolyQuran`, `MaherAlmaikulai`, `Maths`, `words`, `Arab`, `gomal`, `trteep`, `emojis`, `english`, `m3any`, `countries`, `mthal`, `countries_`, `cut`, `deen`, `cars`, `anime`, `emojis_pics`, `pics`, `jobs`, `knzs`, `tashfeer`, `football`, `tarkeeb`

## 02_utilities.py — Utility helpers and message parsing

`get_creation_date`, `API_URL`, `clean_response`, `is_admin_or_owner`, `hams`, `ARQ_API_KEY`, `ARQ_API_URL`, `list_UwU`, `list_Shiaa`, `Find`, `on_zbi`, `guardLocksResponse`

## 03_moderation.py — Group protection, locks and moderation commands

`guardLocksResponse2`, `guardResponseFunction2`, `guardResponseFunction`, `get_for_verify`, `antiPersian`, `guardCommandsHandler`, `guardCommands`, `CallbackQueryHandler`

## 04_callbacks.py — Callback-query handlers and controls

`CallbackQueryResponse`, `monitor_admin_behavior`, `customCummandHandler`

## 05_custom_commands.py — Custom commands, replies and role rules

`addcommand`, `delCustomCommandHandler`, `delcommand`, `customCummandGlobalHandler`, `addcommandg`, `delCustomCommandGHandler`, `delcommandg`, `addCustomReplyDone`, `addreply2`, `addCustomReply`, `addreply`, `addCustomReplyRandom`, `addreplyrandom`, `customrankHandler`, `customRankFunc`, `addPluginHandler`, `plugin_func`, `delRanksHandler`, `del_ranks_func`, `funHandler`

## 06_fun.py — Entertainment and user interaction

`funFunc`, `users_demon`, `is_what_percent_of`, `get_top`, `filter_emoji`, `gamesHandler`, `diceFunc`, `SOURCE_VIDEO`, `SOURCE_GROUP_URL`, `SOURCE_CHANNEL_URL`

## 07_games.py — Games, quizzes and bank systems

`SOURCE_DEV_URL`, `SOURCE_DEV_NAME`, `SOURCE_CAPTION`, `_send_source_menu_orig`, `send_source_menu`, `gamesFunc`, `JK_DEMON_Q`, `JK_DEMON_RAW`, `JK_DEMON_DB`, `JK_DEMON_EXTRA`, `JKDemon`, `jk_demon_active`, `jk_demon_q_markup`, `jk_demon_next`, `jk_demon_guess`, `jk_demon_lose`, `akinatorHandler`, `handle_bank_selection`, `cancel_purchase`, `handle_settings_toggle`, `handle_settings_close`, `get_emoji_bank`, `getRanksHandler`, `get_ranks_func`, `addCustomReplyG`, `addreplyg`, `addreply_media`, `addCustomReplyRandomG`, `addreplyrandomg`, `kick_from_group`, `globalHandler`, `global_filter`, `filtersHandler`, `get_filter`, `globalRandomupdate`, `get_rngp`, `memes`, `quSaad`, `quMaher`, `qu3fasy`, `quBaset`, `randomfiltersHandler`, `get_rn_filter`, `kick_from_gp`, `ChatMemberUpdate`, `get_bot_status`, `JK_PROMO_BTN_MAIN`, `JK_PROMO_BTN_MUSIC`, `JK_PROMO_BTN_PROT`, `JK_PROMO_BTN_BOTH`, `JK_PROMO_BTN_BACK`, `JK_PROMO_KINDS`, `JK_PROMO_ALL`, `JK_PROMO_LOCK`, `jk_dev_base_markup`

## 08_menus.py — Source menu, bot menu and navigation

`jk_promo_menu_markup`, `jk_promo_bot_username`, `jk_promo_build_text`, `jk_promo_kb`, `_jk_promo_ids`, `jk_promo_api`, `jk_promo_run`, `jk_promo_text_handler`, `jk_promo_cb`, `jk_channels_set`, `jk_stats_text`, `jk_channel_bot_status`, `EnableAndDisablegroup`, `id_get_top`, `custom_ids`, `comments`, `addmsgCount`, `addeditedmsgCount`, `JK_SRC_DEV_ID`, `JK_SRC_DEV_LIKES`, `_JK_LINES_F`, `_JK_LINES_M`, `_JK_LINES_U`, `_JK_FEM_NAMES`, `_JK_MALE_NAMES`, `_JK_GENDER_NET`, `_jk_load_gender_net`, `_jk_gender_from_photo`, `_jk_gender_from_name`, `jk_guess_gender`, `_jk_pick_line`, `jk_id_likes`, `jk_id_markup`, `jk_send_short_id`, `_jk_like_db`, `jk_id_like_cb`, `rankGetHandler`, `get_my_rank`, `addContact`, `mutesHandler`

## 09_mute_whisper.py — Mute, whisper and private-message handlers

`mute_func`, `muteResponse`, `del_formutes`, `mutesHandlerG`, `mute_funcg`, `get_size`, `on_send_hmsa`, `open_hms`, `sleep_and_delete`, `to_send`, `private_delRanksHandler`, `private_func`

## 10_bot_settings.py — Per-bot names and developer settings

`sudosCommandsHandler`, `SudosCommandsFunc`, `langslist`, `langs_list_link`, `strings_print`, `printsSites`

## 11_ranks_welcome.py — Ranks, welcome, whispers and rank controls

`private_cssworker_url`, `replaceCode`, `raplaceCodefunc`, `get_sarhni_id`, `sarhniHandler`, `sarhniFunc`, `sarhniHandlerP`, `sarhniFuncP`, `sarhni_callback`, `ranksCommandsHandler`, `ranks_reply_promote`, `ranksCommandsHandlerDemote`, `ranks_reply_demote`, `setWelcomeHandler`, `welcomeFunc`, `get_id`, `send_whisper`, `english_whisper`, `arabic_whisper`, `get_whisper`, `whisper`, `Find`, `JK_PROG_ID`, `JK_NAME`, `JK_DEV_USER`, `JK_DEV_DISPLAY`, `JK_DEV_BTN`, `JK_DEV_BTN_PLAYER`, `JK_DEV_ID`, `JK_LAST_ERR`, `jk_bot_id`

## 12_source_identity.py — Source identity, bot start cards and media

`jk_k`, `jk_is_dev`, `jk_chan_url`, `jk_group_url`, `jk_dev_url`, `jk_add_url`, `jk_mention`, `jk_pick`, `JK_LAST_PICK`, `jk_api`, `jk_kb`, `jk_py_kb`, `jk_bold_ents`, `jk_send`, `jk_edit`, `JK_AI_KEY`, `JK_AI_URL`, `JK_AI_MODEL`, `JK_AI_FREE_URL`, `JK_AI_FREE_MODEL`, `JK_AI_URL_DEF`, `JK_AI_MODEL_DEF`, `JK_AI_SRC`, `jk_ai_on`, `_jk_ai_call`, `jk_ai`, `jk_persona`, `JK_PROG_SARCASM`, `jk_prog_reply`, `JK_PAGE_A`, `JK_PAGE_B`, `JK_PAGE_C`, `JK_PAGE_D`, `JK_PAGE_E`, `JK_PAGE_F`, `JK_PAGE_G`, `JK_MAIN_TEXT`, `JK_PAGES`, `JK_LOCKS_P1`, `JK_LOCKS_P2`, `JK_ENABLES`, `jk_tabs_markup`, `jk_lock_markup`, `jk_enable_state`, `jk_enable_markup`, `JK_LOCK_TEXT`, `JK_EN_TEXT`, `jk_menu_photo`, `jk_menu_swap`, `jk_edit_cb`, `jk_show_main`, `jk_menu_cmd`, `jk_menu_cb`, `JK_QUOTES`, `JK_PHOTO_CACHE`, `JK_PHOTO_TS`, `jk_user_photo`, `JK_BOTPIC_PATH`, `jk_bot_photo`, `jk_bot_photo_path`, `jk_activation`, `jk_send_added_card`, `jk_bot_added`, `JK_I18N`, `jk_lang`, `JK_ENT_ROWS`, `jk_ent_keyboard`, `jk_send_ent_kb`, `jk_start_rows`, `jk_start_caption`, `jk_send_start`, `JK_BIO_CACHE`, `jk_dev_bio`, `jk_dev_card`, `JK_TWEET`, `JK_SARAHA`, `JK_RELIGIOUS`, `JK_QA`, `JK_PROVERBS`, `JK_JOKES`, `JK_RIDDLES`, `JK_ODD`, `JK_FLAGS`, `JK_WORDS`, `JK_PUNISH`, `JK_CHALLENGE`, `JK_WYR`, `JK_AVATAR_STYLES`, `JK_NR_LOCK`, `JK_NR_MEM`, `_jk_nr_order`

## 13_assistant_player.py — Assistant account, music and playback

`jk_pick_idx`, `jk_pick`, `_jk_uniq`, `JK_TWEET_POOL`, `JK_SARAHA_POOL`, `JK_WYR_POOL`, `JK_RELIGIOUS`, `JK_QA`, `JK_PROVERBS`, `JK_JOKES`, `JK_RIDDLES`, `JK_PUNISH`, `JK_CHALLENGE`, `JK_WORDS`, `_jk_qa_unpack`, `jk_send_image`, `_ent_tweet`, `_ent_saraha`, `_ent_relig`, `_jk_wr`, `_ent_qa`, `_ent_proverb`, `_ent_joke`, `_ent_riddle`, `JK_ODD_PAIRS`, `_ent_odd`, `_ent_flag`, `_jk_tafkik_pool`, `_ent_tafkik`, `_ent_punish`, `_ent_challenge`, `_ent_wyr`, `_ent_source`, `_ent_dev`, `_ent_prog`, `JK_ENT`, `jk_private_show_start`, `jk_private_cb`, `JK_ASSIST`, `JK_Q`, `JK_NOW`, `JK_LOGIN`, `JK_TMP`, `jk_run`, `jk_err_text`, `jk_cookies`, `jk_fmt_dur`, `_login_start`, `_login_code`, `_login_pass`, `_login_finish`, `jk_login_start`, `jk_login_code`, `jk_login_pass`, `jk_clean_err`, `jk_cleanup_item`, `_find_fn`, `_call_fn`, `_maybe_await`, `_ctl`, `JK_CLIENTS`, `jk_ydl_base`, `jk_with_client`, `jk_ydl_download`, `jk_download_local`, `JK_NSFW_AR`, `JK_NSFW_AR_RE`, `JK_NSFW_EN`, `JK_NSFW_MSG`, `jk_is_nsfw`, `_mk_stream`, `_play_item`, `_stop_chat`, `_next`, `jk_load_calls`, `_boot`, `_shutdown`, `jk_assist_boot`, `jk_assist_stop`, `jk_assist_ready`, `jk_assist_status`, `jk_resolve`, `JK_CARD_NAME`, `JK_FONT_PATHS`, `JK_SYM_FONTS`, `JK_EMOJI_FONT`, `jk_font`, `jk_raqm`, `jk_shape`, `jk_draw_text`, `jk_draw_fancy`, `jk_owner_id`, `jk_card_name`, `_JK_DEVLBL`, `jk_dev_label`, `jk_draw_heading`, `jk_make_card`, `jk_player_rows`, `jk_announce`, `JK_JOIN_LOCKS`, `_jk_fresh_link`, `_ensure_in_chat`, `_ensure_in_chat_inner`, `jk_support_text`, `jk_sender_name`, `JKNeedAdmin`, `jk_play_safe`, `jk_cmd_play`, `jk_cmd_search`, `jk_cmd_download`, `JK_YT_ASK`, `JK_YT_SRC`, `jk_bot_username`, `_JkMsgProxy`, `jk_cmd_yt`, `jk_yt_play_cb`, `JK_PAUSE`, `JK_RESUME`, `JK_SKIP`, `JK_STOP`, `jk_control`, `JK_CH_SEEN`, `JK_CH_LOCK`, `JK_CH_IDS`, `JK_CH_WORDS`, `jk_claim`, `jk_media_handler`, `JK_ACT_TXT`, `jk_actor`, `jk_control_cb`, `JK_LOCKS`, `JK_LOCK_BY_KIND`, `JK_LOCK_ORDER`, `jk_lock_key`

## 14_safety_controls.py — Chat locks, privacy and developer flows

`jk_lock_cfg`, `jk_lock_allowed`, `jk_lock_perm_msg`, `jk_lock_action_kb`, `jk_lock_scope_kb`, `jk_lock_cmd`, `jk_lock_cb`, `jk_lock_violation`, `jk_lock_punish`, `jk_nsfw_scan`, `jk_nsfw_check`, `jk_lock_enforce`, `jk_del`, `jk_ai_test`, `jk_state_input`, `jk_finish_login`, `jk_dev_flow`, `jk_private_text`, `JK_PROG_USERNAMES`, `JK_PROT_WORDS`, `JK_PROT_IGNORE`, `jk_targets_programmer`, `jk_prog_guard`, `JK_REPLIES`, `JK_SPONT_KEYS`, `JK_PATTERNS`, `JK_CMD_STARTERS`, `JK_MEM`, `JK_LAST_SPONT`, `JK_MY_MSGS`, `jk_note_my_msg`, `jk_chat_worker`, `jk_chat_handler`, `jk_src_replies_toggle`, `JK_WELCOME_DEFAULT`, `_jk_wp`

## 15_welcome_games.py — Welcome messages, image pools and game flows

`JK_WELCOME_PROMPT`, `JK_WELCOME_OK`, `JK_OWNER_CACHE`, `jk_chat_owner`, `jk_welcome_build`, `jk_welcome_cmds`, `jk_welcome_media`, `jk_welcome_join`, `JK_POOL_NAMES`, `JK_POOL_LEGACY`, `JK_POOL_LAST_GROUP`, `jk_pool_key`, `jk_pool_list`, `jk_pool_add`, `jk_pool_pick`, `jk_photo_caption`, `JK_POOL_KINDS`, `jk_send_pool_photo`, `jk_ent_avatar`, `jk_ent_photo`, `jk_pool_counts_text`, `jk_pool_state_input`, `jk_pool_media`, `JK_GAME_LOCK`, `jk_norm`, `jk_alts`, `JK_ALIAS_EXTRA`, `_JK_ALIAS_CACHE`, `_jk_alias_map`, `jk_ent_resolve`, `jk_game_set`, `jk_points`, `jk_add_point`, `JK_GAME_REWARD`, `JK_GAME_T0`, `JK_GAME_CMD_WORDS`, `jk_t0`, `jk_game_secs`, `jk_wrong_ok`, `_JK_GA_CACHE`, `_jk_ga_sets`, `jk_game_attempt`, `jk_game_reward`, `jk_win_msg`, `jk_win_extra`, `jk_answer_check`, `_ent_points`, `JK_GROUP_GAMES`, `JK_GROUP_FUN`, `jk_group_games`, `JK_PERMS_LIST`, `jk_perms_markup`, `jk_perms_target`, `jk_perms_view`, `jk_perm_readonly`, `jk_mar_key`, `jk_umention`, `jk_umention_id`, `jk_marriage_cmds`, `jk_marriage_cb`, `JK_PROG_CARD`, `jk_prog_joined`, `FS_JOIN_BTN`, `fs_fmt`

## 16_forced_sub.py — Mandatory subscription controls and checks

`fs_text`, `fs_key`, `fs_load_saved`, `fs_save`, `fs_load`, `fs_enabled`, `fs_exempt`, `FS_OK`, `FS_OK_TTL`, `fs_cache_ok`, `FS_MISSING`, `FS_MISSING_TTL`, `fs_cache_missing`, `FS_MEMBER_ST`, `fs_is_member`, `fs_missing`, `fs_markup`, `FS_PENDING`, `FS_LAST_WARN`, `FS_LOCK`, `fs_warn`, `fs_done`, `fs_recheck_user`, `fs_poll_loop`, `fs_member_update`, `FS_GROUP_PREFIXES`, `fs_is_group_command`, `fs_private_guard`, `fs_group_guard`, `dv_has`, `dv_apply`, `FS_RANK_RE`, `dv_group_cmd`, `dv_ids`, `dv_list_text`, `dv_group_list`, `FS_ASSIST_BTNS`, `FS_FSUB_BTNS`, `FS_PROG_BTNS`, `FS_OWNER_ONLY`, `FS_BOTPIC_BTNS`, `FS_ALL_BTNS`, `fs_panel_markup`

## 17_developer_panel.py — Developer panel and bot management

`fs_parse_ref`, `fs_channels_text`, `fs_resolve_user_ref`, `fs_devs_text`, `fs_state_input`, `fs_panel_flow`, `fs_panel_text`, `JK_KICK_LIMIT`, `JK_KICK_WINDOW`, `JK_MOD_RE`, `JK_MOD_VERB`, `JK_MOD_INF`, `jk_dev_safe`, `jk_open_perms`, `jk_lift_restrict`, `jk_no_priv`, `jk_kick_inc`, `jk_kick_reset`, `jk_kick_notice`, `jk_punish_text`, `jk_kick_after`, `jk_mod_flow`, `jk_mod_text`, `jk_act_cb`

## 18_moderator_addons.py — Moderator tools and anti-abuse add-ons

`JK_P_ORDER`, `JK_P_LABELS`, `jk_promo_text`, `JK_P_ONLY_ISSUER`, `jk_p_allowed`, `jk_p_cb_edit`, `jk_p_cb_toggle`, `jk_p_cb_save`, `JK_DOT_LAST`, `jk_dot_reply`, `jk_botpic_media`, `JK_ADMIN_ST`, `jk_sync_admin`, `jk_admin_sync_event`, `jk_admin_reconcile_loop`, `JK_PROMO_RE`, `jk_promo_flow`, `jk_owner_ids`, `jk_purge_alert`, `JK_AP_RE`, `JK_APX_RE`, `jk_ap_info_text`, `jk_ap_flow`, `jk_ap_text`, `jk_ap_cb`, `JK_PAGE_A`, `JK_HTML`, `jk_p_esc`, `jk_p_head`, `jk_p_mention`, `jk_p_default`, `jk_p_state_for`, `jk_p_card`, `jk_p_bot_privs`, `jk_p_state_key`, `jk_p_edit_kb`, `jk_p_kb`, `jk_p_apply`, `JK_PROG_LAST`, `JK_PROG_OK`, `JK_PROG_RUNNING`, `jk_prog_ensure`, `jk_prog_ensure_forever`, `jk_prog_welcome`, `jk_prog_member_event`, `jk_prog_on_message`, `JK_ADM_SNAP`, `JK_ADM_VER`, `JK_ADM_TTL`, `JK_ADM_VER_TTL`, `jk_admin_refresh`, `jk_admin_verify`, `jk_admin_live_msg`, `jk_admin_live_cb`, `JK_G_ALERT_ADMIN`, `JK_G_ALERT_OWNER`, `JK_G_ISSUER_PREFIXES`, `jk_g_is_admin`, `jk_g_issuer`, `jk_cb_guard`, `jk_warn_unmute_cb`, `jk_warn_clear_cb`

## 19_interactive_menus.py — Interactive menus, rankings and game cards

`JK_CH_NAME`, `jk_np_footer`, `jk_np_fmt`, `jk_np_part`, `jk_main_text`, `jk_fun_list`, `jk_rank_list`, `jk_dev_visible`, `jk_main_markup`, `jk_np_build`, `JK_NP_PAGES`, `jk_np_text`, `jk_np_markup`, `jk_home_rows`, `jk_home_edit`, `jk_home_cb`, `JK_MAR_AGAIN_H`, `JK_MAR_AGAIN_W`, `JK_MAR_AGAIN_N`, `JK_MAR_TARGET_H`, `JK_MAR_TARGET_W`, `JK_MAR_TARGET_N`, `JK_MAR_DIV_H`, `JK_MAR_DIV_W`, `JK_MAR_DIV_N`, `JK_MAR_NOT_MARRIED`, `JK_MAR_SINGLE`, `jk_mar_text`, `JK_WHO_WORDS`, `JK_WHO_NOT_ADMIN`, `_jk_who_fetch`, `_jk_who_is_admin`, `_jk_who_work`, `jk_who_in_call`

## 20_bank_top.py — Bank, top lists and group-specific systems

`JK_BK_ITEMS`, `JK_BK_ALIAS`, `JK_BK_SELL_RATE`, `JK_BK_LOAN_MINUTES`, `JK_BK_LOAN_INTEREST`, `JK_BK_X2_SECONDS`, `JK_BK_MIN_BET`, `JK_BK_WHEEL_COOLDOWN`, `JK_BK_STOCK_STEP`, `JK_BK_LOCKS`, `JK_BK_LOCKS_G`, `_JK_BK_DIG`, `_jk_bk_norm`, `_jk_bk_lock`, `_jk_bk_floos`, `_jk_bk_set_floos`, `_jk_bk_get`, `_jk_bk_set`, `_jk_bk_has_acc`, `_jk_bk_debt`, `_jk_bk_jailed`, `_jk_bk_dur`, `_jk_bk_x2_left`, `_jk_bk_name`, `_jk_bk_k`, `JK_BK_STK_LOCK`, `_jk_bk_stock`, `_jk_bk_parse_trade`, `_JK_BK_NEW`, `_jk_bk_route`, `_JK_BK_OLD_EXACT`, `_JK_BK_EARN_EXACT`, `_JK_BK_JAIL_OK`, `_jk_bk_is_old`, `_jk_bk_is_earn`, `_jk_bk_need_acc`, `_jk_bk_own_text`, `_jk_bk_h_own`, `_jk_bk_h_own_other`, `_jk_bk_h_trade`, `_jk_bk_stock_trade`, `_jk_bk_h_stock_price`, `_jk_bk_h_my_stock`, `_jk_bk_jail_msg`, `_jk_bk_h_loan`, `_jk_bk_debt_text`, `_jk_bk_h_debt`, `_jk_bk_h_debt_other`, `_jk_bk_h_jail`, `JK_BK_PAY_LOCK`, `_jk_bk_pay`, `_NullCtx`, `_jk_bk_h_pay`, `_jk_bk_h_pay_other`, `_jk_bk_h_wheel`, `_jk_bk_h_top_groups`, `_jk_bk_h_top10`, `_jk_bk_x2_watch`, `JK_BK_HANDLERS`, `_JK_BK_NO_PLAY_COUNT`, `_jk_bk_run`, `_jk_bk_jail_reply`, `jk_bank_plus`, `JK_TOP_TTL`, `JK_TOP_KINDS`, `_jk_tp_clean`, `_jk_tp_name`, `_jk_tp_rank`, `_jk_tp_build`, `_jk_tp_text`, `_jk_tp_rows`, `JK_TOP_MENU_TXT`, `_jk_bk_h_top_menu`, `_jk_top_show`, `jk_top_cb`, `JK_QRB_MAP`, `jk_qrb_norm`, `JK_LEAVE_RE`, `_jk_leave_run`, `jk_leave_cmd`, `JK_TAG_RUN`, `JK_TAG_BATCH`, `JK_TAG_CANCEL_RE`, `_jk_tag_name`, `_jk_tag_run`, `_jk_tag_send`, `jk_tag_cmd`, `jk_tag_cancel`, `_jk_heart_react`, `jk_heart_cmd`

## 21_source_programmer.py — Fixed source-programmer role and controls

`_dv_norm`, `_dv_val`, `_dv_state_key`, `_dv_set_state`, `_dv_clear_state`, `_dv_back_kb`, `_dv_home`, `BTN_BACK`, `_dv_orig_chan_url`, `_dv_orig_group_url`, `jk_chan_url`, `jk_group_url`, `_dv_to_url`, `_dv_orig_announce`, `jk_announce`, `_dv_log_play`, `_dv_contact_skip`, `_dv_user_contact`, `_dv_dev_reply`, `_dv_send_long`, `_dv_users`, `_dv_groups`, `_dv_active_calls`, `_dv_bcast_section`, `_dv_assist_section`, `_dv_assist_call`, `_dv_assist_ok`, `_dv_voice_broadcast`, `_dv_forward_broadcast`, `_dv_resolve_chat`, `_dv_custom_play`, `_DV_CMDS`, `_dv_run_command`, `_dv_state_step`, `jk_dv_private`, `JK_FUN`, `JK_FUN_ALIAS`, `JK_FUN_HEART_UP`, `JK_FUN_HEART_DOWN`, `JK_FUN_PROG_UP`, `JK_FUN_PROG_DOWN`, `JK_FUN_BOT_UP`, `JK_FUN_BOT_DOWN`, `JK_FUN_BOT_FROM_PROG`, `jk_fun_try`, `JK_NAME_REPLIES`, `jk_is_name_call`, `JK_QURAN_REPLIES`, `JK_PROG_RESPECT`, `_JK_SW_CACHE`, `_JK_SW_AMBIG`, `_jk_sw_norm`, `_jk_sw_data`, `jk_swear_ok_words`, `jk_has_swear`, `jk_words_guard`, `jk_swear_allow_cmds`, `jk_channel_seen`

## 22_factory_panel.py — Legacy in-bot factory panel (restricted by hooks)

`FP_FACTORY_ID`, `FP_FACTORY_LOCK`, `_FP_BUL`, `_fp_b`, `FP_OWNER_ROWS`, `FP_FACTORY_ROWS`, `FP_PROG_ROWS`, `FP_DEV2_ROWS`, `FP_LABELS`, `FP_ALIAS`, `FP_LOCKED`, `fp_is_factory`, `FP_BTN_STYLE`, `_FpBlue`, `_fp_markup`, `jk_dev_base_markup`, `fs_panel_markup`, `fp_unbullet`, `fp_playword`, `fp_lock_guard`, `_fp_sender_is_dev`, `_fp_blocked`, `_fp_orig_play`, `_fp_orig_search`, `_fp_orig_download`, `_fp_orig_yt`, `jk_cmd_play`, `jk_cmd_search`, `jk_cmd_download`, `jk_cmd_yt`, `_dv_log_play`, `fp_dump_db`, `fp_restore_db`, `_fp_skey`, `fp_load_source`, `FP_CMDS`, `_FP_ASK`, `_fp_run`, `_fp_resolve_user`, `_fp_state_step`, `fp_private`, `_jk_boot_later`


## Recent behavior additions

- `08_menus.py`: أمر `رتبتي` يعرض «مبرمج السورس» لمعرّف مبرمج السورس، مع الإبقاء على ألقاب بقية المطورين.
- `12_source_identity.py`: تنبيه جروب المطور عند إضافة البوت إلى مجموعة أو قناة.
- `13_assistant_player.py`: تجهيز جروب المطور عند ربط الحساب المساعد، وتصفح أوامر المجموعات من الخاص، والرد على انتهاء المكالمة بمدتها الفعلية من رسالة خدمة تيليجرام.
- `19_interactive_menus.py`: زر العودة من قائمة الأوامر في الخاص يرجع إلى واجهة `/start` الأصلية.
- `22_factory_panel.py`: حذف زري رفع/تنزيل أدمن قناة من لوحة التحكم مع بقاء النظام الحالي.
- `19_interactive_menus.py`: لعبة الزواج تستخدم 28 ردًا عشوائيًا للطلاق، بلهجة مصرية خفيفة، ومنشن للطرفين مع موازنة المزاح والتهدئة.


## إضافات إدارة وسائط التسالي
- `factory/handlers/fun_media.py`: قسم مصنع مستقل يُدار مباشرة من الخاص، مع دعم اختياري لجروب تحكم، ورفع المرفقات بالرد على الملصق/الفيديو أو باختيار القسم ثم إرسال الملف.
- `bot/parts/06_fun.py`: `jk_fun_factory_media_items`, `jk_fun_send_factory_media`, `jk_fun_spit`, `JK_SPIT_REPLIES`.
- `bot/parts/21_source_programmer.py`: يرسل المرفق العشوائي المخصص لكل أمر رفع (كيك، عسل، نصاب، حمار، بقرة، كلب، قرد، تيس، ثور، هكر، دجاجة، ملكة، صياد، خروف) وأمر «تف» مع رد النجاح عند توفره؛ يظل النص وحده عند غياب الوسائط.
- الأمر `تف`: يرد عشوائيًا بلهجة مصرية ويمنشن صاحب الأمر والهدف، ويتطلب الرد على رسالة الهدف.


## روابط التشغيل ووسائط التسالي
- بطاقتا بدء البوت والإضافة للمجموعات تستخدمان روابط تشغيل البوت المدفوع الخاصة به عند ضبطها؛ روابط السورس العامة تظل من إعدادات المصنع.
- أمر «المطور» يعرض مالك البوت، وأمرا «مبرمج السورس» و«مطور السورس» يعرضان هوية مبرمج المصدر.
- قسم وسائط المصنع في الخاص يقبل ملصقات ثابتة ومتحركة وفيديوهات في كل أوامر الرفع وأمر «تف» (زر إضافة وزر عرض لكل أمر)، عبر زر اختيار ثم إرسال الملف أو عبر الرد على الملف وكتابة أمر الإضافة؛ لا يلزم إنشاء جروب للمصنع.
- مسار الوسائط مشترك بين كل البوتات؛ عند غياب مرفق يستمر الرد النصي المعتاد.

## صلاحيات الخروج والتصفية
- أوامر «بوت اخرج» و«بوتي اخرج من المجموعة» متاحة لمالك البوت ومبرمج السورس فقط، ولكل منهما ردود عشوائية منفصلة قبل مغادرة البوت.
- أوامر تصفية الأعضاء لا ينفذها إلا مبرمج السورس؛ رسائل بقية المستخدمين، بما فيهم مالك البوت، تُتجاهل بصمت دون رد أو تنبيه، وكذلك ضغطهم على أزرار التصفية.

- ترقية مبرمج السورس في القنوات تُعاد عند انضمامه أو عند منح البوت الإشراف، كما تُراجع القنوات المسجلة بعد اتصال البوت دوريًا لاستدراك العضوية السابقة.

## 30_reply_dedup.py — Duplicate-reply guard

`rd_taken`, `rd_claim`, `rd_release`, `rd_guard`, `reply_dedup_guard`
Early guard (group -60) that refuses a keyword already used by a normal, random, global or global-random reply (or being added by someone else). Lives in its own unlocked file so the protected `07_games.py` stays byte-identical.

## 31_fun_fix.py — Fun (التسلية) and «تف» reliability

`jk31_patch_parse_mode`, `jk31_reply`, `jk31_send_media`, `jk31_fun_spit`, `jk31_fun_command`, `jk31_fun_hint`, `jk31_fun_disabled_hint`
Normalises string parse modes, sends text + media with step-by-step fallbacks, never swallows errors in «تف», and tells the group when التسلية is disabled. Unlocked file; the protected `06_fun.py` stays byte-identical.

## 32_replies_menu.py — «اوامر الردود» page look

`JK32_RD_BODY`, `jk32_apply`
New dash + bracket layout for the replies commands page (and the replies block of the legacy page C). Short enough that the menu photo stays as the caption's picture.

## 34_admin_title.py — «رفع ادمن + لقب»

`jk34_parse`, `jk34_clean_title`, `jk34_set_title`, `jk34_issuer_can_promote`, `jk_p_apply` (wrapper that keeps the title when permissions are edited), `jk34_flow`, `jk34_text`
Handles `رفع ادمن <لقب>` (reply), `رفع ادمن @user <لقب>`, `رفع ادمن <id> <لقب>`. The title is any text incl. decorated letters (max 16 chars, emoji stripped if Telegram rejects them). The issuer must keep the bot rank gate and hold Telegram's «add admins» right (owner/devs exempt). Plain `رفع ادمن` without a title still goes through 18_moderator_addons. Unlocked file.

## 35_plain_fun.py — Plain-text entertainment

`_jk35_plain`, `_ent35_*`
Replaces the JK_ENT handlers for تويت / صراحه / معلومات دينيه / اسئله / امثله / نكته / فزوره / عقاب / تحدي / لو خيروك so the bot sends the text itself, without the «◂ فزورة:» style prefixes, in private chats and groups. Quiz-type games keep the wrong-answer reveal («اجابه خاطئة / الاجابه هي : …»). Unlocked file.

## 36_quick_pin.py — Quick pin («ث» / «ثبت»)

`jk36_clean`, `jk36_is_admin`, `jk36_flow`, `jk36_text`
Any admin (bot rank «ادمن» and above, or a real Telegram owner/admin with the pin-messages right) replies to a message with `ث` or `ثبت` and the bot pins it. A non-admin who replies with it gets «يجب انت تكون ادمن للقيام بذلك»; silent when there is no reply. The old `تثبيت` / `الغاء التثبيت` commands (managers and above) are unchanged. Unlocked file.

## Forced-subscription prompt in groups (26 + 16)

`_jk26_fsub_prompt_requested` now also returns True for any group command (`fs_is_group_command`: slash commands, bot-name prefix, and the `FS_GROUP_PREFIXES` words incl. ايقاف / كتم / ث / ثبت / تشغيل ...). A non-subscriber using one gets «عذراً عمري انت غير مشترك بقناه البوت» + join button instead of silence, like the classic bots; plain chat messages stay silently gated. Subscribed users are untouched. Tests: `tests/test_fsub_group_commands.py`.

## Forced-subscription prompt: always visible (16)

`fs_warn` no longer "refreshes" an old prompt up in the chat history (that looked like the bot ignoring the user). Every blocked command now gets a fresh reply at the bottom (flood guard: 3s in groups, 1s in private; `/start` never throttled); the user's previous prompt in that chat is deleted so one stays visible. If Telegram rejects the button message, a plain-text prompt with the channel link is sent instead. `fs_text(missing)` keeps the classic first line and adds the channel name + «اشترك من الزر تحت وارجع اكتب الأمر». Once the user joins, the poll loop edits the prompt to «تم التحقق الإشتراك ♥» and the bot works normally.

## Forced-subscription fix: prompt was never sent (16 + 26)

Root cause: Pyrogram's `stop_propagation()` raises `StopPropagation`. `fs_group_guard` / `fs_private_guard` called it BEFORE `fs_warn`, so the join prompt was never sent and every non-subscriber was swallowed silently. The guards now send the prompt first and stop propagation last. In the 26 wrapper `stop_propagation()` was inside a `try/except Exception`, which turned it into a bogus «تعذر التحقق من الاشتراك» notice; it now runs after the try block. Tests use a fake `stop_propagation` that raises like Pyrogram (`tests/test_forced_sub_gate.py`).

## Forced-subscription message text (16)

`fs_text` is now the single classic line «⌁: عذࢪاً عمࢪي انت غيࢪ مشتࢪك بقناه البوت» (no channel line / extra sentence); the channel is only in the join button.

## Forced-subscription: instant leave/join detection (26 + factory/fsub_proxy.py)

The factory verifier used to trust a cached «is a member» answer for 30s, so a user who had just left the channel still passed. Commands (the same set that triggers the join prompt) and every private message now send `fresh: true`; the verifier then re-asks Telegram (reusing an answer only if it is under 1.5s old, to absorb spam). Plain group chat keeps the 30s cache so a busy group cannot exhaust the factory bot's Telegram rate limit. The flag travels through the thread-local `_JK26_FSUB_CTX` set by `_jk26_wrap_fsub_guard`.

## Forced-subscription: ignore chatter, prompt only on real commands (16)

`fs_is_group_command` is now strict. It is True only for: slash commands, the bot's name, command words with arguments (`FS_CMD_ARGS`: شغل / تشغيل / كتم / قفل / رفع / ث / ثبت ...), and short commands (`FS_CMD_SHORT` + `JK_CMD_STARTERS` + `JK_ENT` keys: بوت / ايدي / تويت / كنز ...). Messages longer than 7 words (or 3 words for short commands) are conversation and are ignored silently for non-subscribers: no prompt, no bot processing. Flood guard (`fs_warn`): per user per chat at most 3 prompts per 120s, 5s apart; after that the user is ignored until the window passes. Private chats are unaffected.

## Forced-subscription: context-aware commands (16 + 26)

`fs_is_group_command(text, message)` now understands who the message is for. The join prompt appears only when the message is really addressed to THIS bot; everything else stays silent (non-subscribers are still blocked from using the bot, but nobody is spammed):
- Reply to another member (`fs_reply_kind` = human): chat unless it is an action on that member/message (`FS_REPLY_VERBS`: كتم / حظر / طرد / ث / ثبت / رفع ادمن / تنزيل مميز / ايدي ...), kept to ≤4 words. «بوت» typed as a reply to a member is chat.
- Reply to the bot's own message: addressed to the bot, prompt allowed.
- `/cmd@other_bot` is ignored; `/cmd@this_bot` and plain `/cmd` count.
- A command word starting a sentence is not enough any more: `fs_obj_rule` needs a bare verb, or verb + @mention / number / known object (`FS_OBJECTS`, lock names from `JK_LOCKS`). «حذف الرسالة دي يا عم» / «رفع حاجه من الارض» / «رابط الجروب فين» are chat.
- Flood guard: a real command always gets the prompt (≥1 s apart per user per chat, effectively no cap); chat never does.
Tests: `tests/test_fsub_group_commands.py`.

## 37_play_ask.py — Bare «شغل» asks for the song

`jk37_has_media`, `jk37_should_ask`, `jk37_bare_play`
«شغل» / «تشغيل» / «فيد» / «فيديو» alone (no song name, not a reply to an audio/video file) in a group with music enabled now answers «الرجاء كتابة اسم الاغنيه لتشغيلها» (quoted reply), like Al-Naqeeb bot. With a name, or as a reply to a file, the old player flow is unchanged. Runs at group -402, after the forced-subscription guard. Unlocked file.

`jk_cmd_play` is also wrapped in 37: with no assistant account ready it sends «جاري التشغيل انتظر قليلاً ..🚦» and then edits that same message to «مافيش حساب مساعد مضاف في البوت ⛔» (like Al-Naqeeb bot). With an assistant ready the old flow runs unchanged.

Update (37): the wait message is now «جاري التشغيل انتظر قليلاً ..⚡» which is edited in the same second to «..🚦» (then to the result), via `jk37_send_wait` / `Jk37Msg`, for every play command like Al-Naqeeb bot.

## Forced-subscription: the guard decides by itself (16)

`fs_group_guard` now calls `fs_prompt_wanted(m)` (same rules as `_jk26_fsub_prompt_requested`) before sending anything: chat from a non-subscriber is blocked silently, only real commands get the prompt. Reason: the 26 wrapper patches `dispatcher.groups` at load time, but Pyrogram 2.0.x registers handlers asynchronously, so the wrapper could find nothing to patch and every message from a non-subscriber got the prompt. The decision no longer depends on the wrapper. Tests: `tests/test_forced_sub_gate.py`.

## Search, join welcome, and "answer commands only" (37 + 16 + 14)

- **Search (37):** `بحث` alone → «بحث اكتب شيئ للبحث .🚦». `بحث <نص>` → up to 5 YouTube results in Al-Naqeeb format: `عنوان - … / المدة - … / المشاهدات - 4.950.531 / القناة - … / الرابط` (blocks separated by a blank line, no link preview). `jk37_bare_text`, `jk37_search_blocks`, `jk_cmd_search` (wrapper, keeps the factory «يوت معطل» check and NSFW guard).
- **Join welcome (16):** `fs_group_guard` never touches service messages (`m.service` / `m.empty` as well as new/left members), so a joining member is welcomed whether or not he subscribed, and never sees the join prompt because of joining.
- **Answer commands only (14):** unprompted greeting replies (سلام / صباح الخير / مساء / تصبح على خير / hello, `JK_SPONT_KEYS`) are now OFF by default; a group can turn them on with the key `{chat_id}:spontOn:{bot}`. The bot's name inside a sentence replying to ANOTHER member is no longer a call to the bot. Replies to the bot's own messages, `@username`, name-first messages and commands work as before.

## Forced-subscription: chat is never gated (16 + 26) — supersedes earlier "blocked silently" notes

A non-subscriber's ordinary group chat, media and anything that is not a bot command now flows through the bot exactly like a subscriber's: the protection (locks, anti-spam ...) works on it and no prompt is shown. `fs_group_guard` returns early (no Telegram membership lookup either). Only a real bot command from a non-subscriber (`fs_prompt_wanted`) is checked, blocked and answered with the join prompt.

## 38_channel_protection.py — Channel protection (delete-only locks, chat lock, photo lock)

`jk_chp_key`, `jk_chp_is_on`, `jk_chp_owner`, `jk_chp_is_owner_post`, `jk_chp_delete`, `jk_chp_nsfw`, `jk_chp_violates`, `jk_chp_parse`, `jk_chp_command`, `jk_chp_cb`, `jk_chp_enforce`

## 39_programmer_admin_mute.py — Programmer-only admin mute (auto-delete messages)

`_pam_is_programmer`, `_pam_key`, `_pam_parse`, `_pam_resolve`, `_pam_bot_can_delete`, `_pam_handle_command`, `_pam_programmer_commands`, `_pam_delete_muted`

## 40_private_downloads.py — Private /song and /video downloads + bot command menu

`jkdl_parse`, `jkdl_dur`, `jkdl_caption`, `_jkdl_process`, `_jkdl_start`, `jkdl_private`, `jkdl_to_audio_cb`, `jkdl_register_commands`

## 41_channel_replies.py — Channel replies for «بوت» and bare «شغل»

`jkch_is_bot_call`, `jkch_call_reply`, `jkch_channel_replies`

## 42_adhan.py — Adhan: Cairo prayer times, sticker + message, adhan audio in the call

`JK42_T` (bot/adhan_times.py), `jk42_action`, `jk42_handle`, `jk42_cmd`, `jk42_tick`, `jk42_loop`, `jk42_fire`, `jk42_fire_chat`, `jk42_send_alert`, `jk42_call_adhan`, `jk42_audio`, `jk42_download`, `jk42_setting`, `jk42_file_setting`

## parts/43_admin_fast_check.py
Fast admin verification. Overrides `JK_ADM_TTL` / `JK_ADM_VER_TTL` (from the sealed `18_moderator_addons.py`) to 3 seconds and runs a daemon poller that re-reads the real admin list of every chat active in the last 3 minutes every 3 seconds, so a demoted admin loses the bot rank almost immediately. Names: `JK_FAST_ADMIN_SEC`, `JK_FAST_ACTIVE_SEC`, `JK_FAST_MAX_CHATS`, `JK43_ACTIVE`, `jk43_mark`, `jk43_note_msg`, `jk43_note_cb`, `jk43_active_chats`, `jk43_cycle`, `jk43_loop`.

## parts/44_fsub_strong.py
Strong forced-subscription verification. Replaces `fs_is_member` with a three-state check (member / confirmed not member / could not verify). Unverifiable answers are retried once, and a user Telegram confirmed in the last 30 minutes keeps access (`FS_GRACE_SEC`); a never-confirmed user stays blocked. A "not a member" answer for a recently confirmed user is asked again before the prompt is shown (`FS_DOUBLE_CHECK_SEC`). `FS_MISSING_TTL` lowered 8s -> 2s. Names: `FS_GRACE_SEC`, `FS_DOUBLE_CHECK_SEC`, `FS_RETRY_DELAY`, `FS_KNOWN_OK`, `_fs44_ask`, `_fs44_lookup`, `fs_is_member`. The factory verifier (`factory/fsub_proxy.py`) now retries 429 / 5xx / timeouts up to 3 times and keeps a confirmed member for up to 1 hour when Telegram is unreachable (`_STALE_GRACE`).


## parts/48_live_telegram_rank.py
`mod_pls` / `owner_pls` also accept the REAL Telegram status: the group creator counts as owner level, an administrator holding «add admins» (`can_promote_members`) counts as manager level, so they no longer get «هذا الامر يخص ( المدير وفوق ) بس». Cached `JK48_TTL` seconds; if Telegram cannot be asked the stored-rank answer is returned unchanged. Names: `JK48_TTL`, `JK48_CACHE`, `jk48_level`. Also: `رفع ادمن + لقب` now answers with the normal «تم رفع العضو ادمن بنجاح ✅» (title is still set, never mentioned).

## parts/49_live_admin_truth.py
Telegram is the source of truth for admin power, checked live (`JK49_TTL` = 1s cache, member-update event refreshes it the same second, groups and channels). `admin_pls` passes any live owner/admin and drops the mirrored «ادمن» rank of anyone Telegram says is not admin; `mod_pls` passes the live owner and admins with «add admins»; `owner_pls` passes the live owner. When a known admin turns into a member the chat ranks (ادمن/مدير/مالك/مالك اساسي) of that user in that chat are removed at once (`jk49_revoke`); global developer ranks and the bot owner are untouched. If Telegram can't be asked the stored rank decides. «كتم» and the mention-based «الغاء الكتم» now need ادمن وفوق. Names: `JK49_TTL`, `JK49_CACHE`, `JK49_LAST`, `jk49_live`, `jk49_note`, `jk49_revoke`, `jk49_member_event`.

## parts/50_started_card.py
Writes `storage_card.json` (storage-group id and invite link) next to `instance.json` once the assistant account has built the group; the factory reads it for the «تم تشغيل بوتك بنجاح» card (see `factory/started_card.py`). Names: `JK50_FILE`, `jk50_write`, `_jk50_link`.

## parts/51_not_modified_guard.py
Installs `bot/msg_guard.py`: pyrogram's edit methods swallow MESSAGE_NOT_MODIFIED (sync and async callers), all other errors still raise. The factory installs the same guard from `factory/handlers/__init__.py`.

## parts/52_owner_vs_programmer.py
«المطور» = صاحب البوت اللي صنعه من المصنع، «مبرمج السورس / مطور السورس» = مبرمج السورس، لكل الناس. `jk_owner_url()` (t.me/username او tg://user?id، كاش 10 دقايق)، `jk_start_rows` معاد تعريفها بزر المطور = صاحب البوت، callback «jkp:lang» بنفس الزر، وhandler للجروبات (group=-403 لوحده، لأن -400 واخده 13 وPyrogram بيشغّل handler واحد لكل group) لـ«المطور/مطور». `19_interactive_menus.jk_home_rows` بقت بنفس الزر. `jk_dev_url()` لسه لمبرمج السورس (رسائل «انضم مبرمج السورس» و«اشترك مع مبرمج السورس» وسطر Developer by).

## parts/53_channel_adder.py
Channels: when the bot is added as admin the actor is saved (`jk_chp_ctl_key`, value `id|normalized name`) and the bot posts «صلي على النبي وتبسم ♥️✨»; «.» alone in a channel gets the same reply. `38_channel_protection` uses `jk_chp_controller(c, cid)` (the admin who added the bot while still admin, else the channel owner): he and the channel owner can confirm قفل/فتح (الروابط والباقي), the request message deletes itself after 60 seconds, and signed posts of both are never deleted. Part 49's member-update handler moved to group -3315 so it no longer shares -3312 with the channel purge guard.

## parts/54_no_assistant_notice.py
While `AssistSession` is empty the bot sends the owner (`jk_owner_id()`) «- مافيش حساب مساعد في البوت اضف حساب مساعد الان ⚠️» in private every hour and pins it; the previous notice is deleted (that unpins it). Linking an assistant deletes the pinned notice and stops it. Timing lives in the DB (`NoAssistNoticeAt`, `NoAssistNoticeMsg`), failures retry after 5 minutes. Names: `jk54_tick`, `JK54_INTERVAL`, `JK54_TEXT`.

## parts/55_photo_fallbacks.py
`jk_bot_photo(c)`: photo set for the bot (`BotPhoto`) > the bot's own Telegram profile photo > the bot owner's personal photo > the source programmer's photo (resolved by username from `SOURCE_DEV_URL`, then by id); steps 2-4 cached 60s (`JK55_CACHE`). `_send_source_menu_orig` is redefined: source video if set, else the source channel's photo (`jk55_channel_photo`, from `SOURCE_CHANNEL_URL`), else `jk_bot_photo`, else text only.

## parts/56_stats_section.py
«الاحصائيات» بقت قسم: زر `قسم الاحصائيات` في لوحة المطور بيعرض الارقام (`jk_stats_text`) وتحته ازرار المجموعات / المستخدمين / القنوات + رجوع. صف (المجموعات/المستخدمين) اتشال من اللوحة الرئيسية. `_dv_run_command` متغلّف بأمرين جداد (`stsec`, `chans`)، و`_dv_groups` بقت من غير القنوات، و`_dv_channels` قائمة القنوات (اسم | ايدي | يوزر او رابط دعوة موجود). كل ده وقت التحميل من غير لمس الملفات المقفولة بالختم. Names: `jk56_section`, `jk56_stats_kb`, `_dv_channels`.

## parts/58_chat_discovery.py
اكتشاف المحادثات اللي البوت منضم فيها اصلا: `jk33_candidates` معاد تعريفها بتضيف مرشّحين من (1) كل قوائم المجموعات/القنوات واعدادات الجروبات لكل بوتات المصنع (`jk58_factory_pool`، استعلام Postgres) و(2) محادثات الحساب المساعد (`jk58_assistant_pool`)، و`jk33_check` بتسجل «مش موجود» 24 ساعة (`jk58:nope`). التسجيل نفسه بيتم في `jk33_sync` (القناة بس لو البوت مشرف). دفعات `JK58_PER_RUN`، الباقي بيكمل كل 90 ثانية، وفحص دوري كل ساعة (`jk58_loop`).

## parts/59_instant_photo.py
صور فورية: `jk_user_photo` معاد تعريفها (12 مختوم): بتسأل تليجرام (`get_chat`) كل مرة وتقارن `file_unique_id`؛ نفس الصورة = نفس الملف المحمّل، اتغيرت = تنزيل فوري، اتشالت = بترجع None فالسلسلة (صورة البوت > صاحب البوت > مبرمج السورس) تكمل. لو تليجرام فشل لحظيا بترجع آخر نسخة محمّلة. `JK55_TTL = 0`.

## parts/60_demote_chain.py
زر تأكيد «منع التصفيه» (`jkap:y`) معاد كتابته (18 مختوم) في group=-1667: بيقرا `promoted_by`، يرتب الاعمق الاول (اللي رفعه حد رفعه البوت قبل الوسيط) عشان السلسلة ما تنقطعش، ويضم البوتات (ماعدا البوت نفسه والبوتات اللي صاحب الامر رفعها بنفسه). `jk60_chain_depths` / `jk60_order` دوال صافية بتتختبر في `tests/test_demote_chain.py`.
الزر بيـ«نزّل» بس (بدون حظر)، وبعده صاحب الامر يرفع اللي يبيهم بـ «رفع ادمن».

## parts/61_bot_purge_guard.py
حماية من بوتات التصفية (القديم في 04 بيتجاهل `admin.is_bot`): بوت غير بوتنا بيحظر `JK_KICK_LIMIT` اعضاء خلال 24 ساعة = يتحظر هو + اللي رفعه (`promoted_by`) + تنبيه للمالك. مستثنى: مبرمج السورس/المطورين، بوت رفعه المالك او بوتنا. handler في group=-7061.

تحديث 14_safety_controls: حماية مبرمج السورس (`jk_prog_universal_guard` / `jk_prog_guard`) بقت لاوامر الاذى بس (كتم/حظر/طرد/تقييد/تحذير/تنزيل ادمن) والاساءة. «رفع ادمن» والبنك والالعاب (زواج، فلوس، روليت...) و«تنزيل كيكه/عسل...» مش بتتحجب، والحارس بيتخطى مبرمج السورس نفسه. الدالة `jk_prog_command_is_harmful`.

## 62_programmer_self_admin.py — source programmer self promote/demote
Only the source programmer can promote or demote himself (admin/مشرف); nobody else can promote or demote him (groups here, channels in 23_channel_admins, titled promote in 34_admin_title). Wraps `jk_promo_flow` because the sealed 18_moderator_addons stays byte-identical. Other members still cannot demote themselves.

## 63_paid_dev_join.py — paid-bot developer joins like the source programmer
The bot owner on a **paid** plan (`RUNTIME_CONFIG.plan == "paid"`; not the source programmer, not a factory developer) gets, when he joins: in groups a welcome card (his photo + «انضم مطور البوت الي هنا الان» + a button with his name) and automatic admin promotion with the bot's real rights (title «مطور البوت»); in channels automatic promotion only (no message, `can_promote_members` is not delegated, same as the programmer). Also promoted when the bot itself becomes admin in a chat where he already is. Free bots: no effect. Names: `jk63_dev_id`, `jk63_is_dev`, `jk63_group_ensure`, `jk63_channel_ensure`, `jk63_ensure`, `jk63_welcome`, `jk63_joined_message` (group=-3337), `jk63_member_event` (group=-3338), redefined `jk_welcome_member` (no ordinary welcome on top of the card) and `jk45_trusted_target` (no confirm step needed for him).

37_play_ask.py (follow-up): after a bare «شغل/تشغيل/فيد/فيديو» (or «بحث») the bot remembers the asker for 120 s (`JK37_PENDING`, `jk37_set_pending`, `jk37_take_pending`); his next plain text in the same group is played/searched as the name (`jk37_pending_answer`, group -3950). Another command, «الغاء», a `/` command, a control word, or text over 100 chars cancels the wait. Only that user in that chat.

## 64_no_permission_link.py — one permission-denied message, linked to the bot
Wraps `Message.reply` / `reply_text` once at load. Any short reply containing «عذراً الامر يخص…», «هذا الامر يخص…» or «انت لا تملك الصلاحيه لفعل هذا» is replaced by `<a href="https://t.me/<bot>">انت لا تملك الصلاحيه لفعل هذا ✨</a>` (HTML, no preview). Other replies untouched; without a bot username the plain text is sent. Names: `jk64_is_denial`, `jk64_link_text`, `jk64_wrap`, `jk64_install`.

64 (update): control-command denials («يجب انت تكون ادمن للقيام بذلك» / «يجب ان تكون ادمن لتنفيذ الامر» / «لاستخدام الامر») are rewritten to «يجب انت تكون مشرف لاستخدام الامر 🖱️» (plain text); «تاك» in 20_bank_top answers the same to non-managers. Moderation denials (كتم/حظر...) keep the blue link «انت لا تملك الصلاحيه لفعل هذا ✨».

## 65_global_replies_alias.py
«الردود العام» / «الردود العامة» (and «مسح الردود العام/العامة») are rewritten to «الردود العامه» by an early handler (group -3960, no stop_propagation) because the original commands in sealed 07 / 10 compare the text literally.

## 66_channel_bans.py — channel ban system (by id or username)
Commands typed as a post inside the channel (channel posts carry no author): «حظر <id|@user>», «الغاء حظر / الغاء الحظر / رفع الحظر <id|@user>», «المحظورين», «مسح المحظورين». The bot needs admin with `can_restrict_members`. Same gate as channel promote (23): if every possible poster may restrict (or is owner/developer) the command runs at once, otherwise a ✅/❌ confirm button appears and only the owner / an admin with `can_restrict_members` / a developer can press it. The command post is deleted and the reply self-deletes. Owner, the bot, the source programmer, bot developers and admins cannot be banned; a ban reply carries an «الغاء الحظر» button. «مسح المحظورين» unbans up to 5000 per run (FloodWait-safe). Names: `jk66_parse`, `jk66_ref`, `jk66_lookup`, `jk66_ban`, `jk66_unban`, `jk66_list`, `jk66_clear`, `jk66_perform`, `jk66_post_flow`, `jk66_post_cmd` (group -1597), callbacks `jkchb:` (groups -1676 / -1677). Group commands in 03_moderation are unchanged.

## 67_member_denial.py — denial for regular members, with or without a reply
Early group handler (group -3955). A member without the rank who types a moderation command alone («حظر», «طرد», «كتم», «تقييد», «الغاء الحظر», «الغاء الكتم», «رفع القيود», «مسح المحظورين» ...) or the command + `@user`/id gets «انت لا تملك الصلاحيه لفعل هذا ✨» (turned into the blue bot link by 64) and the command stops there. Before this the bare form without a reply was ignored silently. Levels match the original commands: كتم / الغاء الكتم = `admin_pls`, everything else = `mod_pls`. People who do have the rank pass through untouched. Names: `JK67_COMMANDS`, `jk67_normalize`, `jk67_level`, `jk67_allowed`, `jk67_denial`.

## 68_no_results_wording.py — «لا يوجد ...» instead of «« مافيه ...»
Wraps `Message.reply` / `reply_text` and `CallbackQuery.answer` once at load (same technique as 64). A one-line reply that starts (after the bot symbol `jk_k()`) with «مافيه» / «ما فيه» / «مافي» becomes «لا يوجد <rest>» with no symbol: «مافيه محظورين» → «لا يوجد محظورين», «مافيه مقيديين» → «لا يوجد مقيدين» (typo fixed). «مافي ولا ميزة…» → «لا يوجد ميزة…». Multi-line or >120-char replies and everything else are untouched. 03_moderation (محظورين/مقيدين) and 66 were also edited directly. Names: `jk68_rewrite`, `jk68_wrap`, `jk68_install`.

15 (fix): `jk_prog_joined_member_update` (source programmer card via membership update) now treats `old_chat_member = None` as a join. Joining a public group through its link arrives with no previous member record, so the old check (`old status in LEFT/BANNED`) skipped the card in every public group and it only showed in private ones (which still deliver the «joined» service message). The card is still sent once per join (`jk_prog_welcome_once`, 5 s per chat). Requires the bot to be admin in the group (Telegram sends membership updates to admin bots only). Test: tests/test_prog_join_card.py.

## 70_fsub_universal.py — Forced subscription on every use of the bot

`fs_is_group_command` (extended), `fs70_command_words`, `fs70_extra_usage`, `fs70_callback_blocked`, `fs70_callback_guard`, `fs70_inline_guard`

## 71_whisper_popup.py — Whisper popup window

`hp_plain`, `hp_is_dev`, `hp_notify_snooper`, `jk_hms_callback`

## 74_group_fsub.py — Per-group forced subscription + bot-permission wording (like the reference bot)

`JK74_*` texts, `jk74_cfg`, `jk74_save`, `jk74_cmd`, `jk74_parse_ref`, `jk74_group_cmd` (group -3958), `jk74_gate` (group -1000000000000000004), `jk74_member_state`, `jk74_exempt`, `jk74_send_prompt`, `jk74_member_event` (group -3340), `jk74_rewrite`, `jk74_install`
Paid bots only (free bots keep the «هذا الامر في وضع المدفوع» message from 03/hooks). In a group: `تفعيل الاشتراك` → «ارسل رابط القناة الان» → the sender replies with the channel link / @user / id → the bot must be admin in the channel («يجب ان تقوم بترقيه البوت مشرف في القناه») and in the group with delete rights («انا لا امتلك الصلاحيات الكافيه للقيام بذلك ✨») → «تم تفعيل الاشتراك الاجباري بنجاح .». `تعطيل الاشتراك` → «تم تعطيل الاشتراك الاجباري بنجاح .». `قناة الاشتراك` shows it. Who may run it: `admin_pls` (any real Telegram admin, bot rank ادمن+, developers, the assistant account); a plain member gets «انت لا تملك الصلاحيه لفعل هذا ✨».
Gate: a non-subscribed member (not admin/developer/bot) gets the message deleted and «🚦 يجب ان تشترك في القناة :\n« link »» + button «🚦 اضغط هنا للأشتراك القناة» (one prompt per user per 8 s; the prompt is removed when he joins the channel). A join into the group only prompts. If Telegram cannot verify (bot no longer admin in the channel) nothing is deleted and the group gets «يجب ان تقوم بترقيه البوت مشرف في القناه» at most once an hour. Config key: `{chat_id}:gfsub:{bot}` (JSON). The old global forced subscription (channels added from the developer panel in private) is unchanged; from a group the commands now control the group's own subscription.
Wording: `Message.reply` is wrapped once (same technique as 64/68) so the bot-lacks-rights replies of sealed/other files read «انا لا امتلك الصلاحيات الكافيه للقيام بذلك ✨» (bot not admin / no «add admins» / no «ban» right) and the can't-demote reply reads «لا يمكنني تنزيل هذا المستخدم من قائمه المشرفين ✨» (bot has the right but didn't promote that admin, or he is the owner). Tests: `tests/test_group_fsub.py`.

## 76_fast_buttons.py — fast /start and source buttons
The source video (and the /start photo when it is a local file) was re-uploaded to Telegram on every press, and the source card then needed a second request to colour its buttons. Now the first send uploads as before and stores the returned `file_id` (memory + `{bot}:jk76fid:*` in the DB, keyed by path/mtime/size); every later press is one Bot API call by `file_id` with the coloured buttons already in it. If that call fails the old path runs and the cache is dropped. `send_source_menu` and `jk_send_start` are redefined here because 07/12 are sealed. In `/start` the photo/caption/keyboard are prepared in parallel with the «صلي علي النبي» message (order unchanged). Tests: `tests/test_fast_buttons.py`.

## 77_fast_dispatch.py — filters evaluated inline
Pyrogram 2.0.x runs every plain (sync) filter in the thread pool, and composite filters (`group & text`) hop once per component, so one update caused hundreds of thread hops across the 150+ handlers / 70+ groups before the real command ran. This part replaces `AndFilter/OrFilter/InvertFilter.__call__` and `Handler.check` so sync filters are evaluated directly (async filters are still awaited; handler callbacks are untouched). The project only uses Pyrogram's built-in pure filters (no custom `filters.create`). A self-check runs at load and restores the originals on any mismatch; `JK_FAST_DISPATCH=0` turns it off. Startup log line: `fast dispatch: ON`. Tests: `tests/test_fast_dispatch.py` (against a Pyrogram-shaped stub; real Pyrogram is not installed in the build sandbox).

## 78_ping.py — «بنج»
One raw MTProto `Ping` round trip, shown as `🏓 PONG!!` / `⚡ 151.848 ms`. The old command in 13 measured send + edit (two round trips), so its number was about double. Runs before 13's handler and stops propagation. Tests: `tests/test_ping.py`.

## 95_silence_perm_notices.py — no more «تعديل صلاحية البوت» messages
When the bot's admin rights are cut in an enabled group, 07 sent «تم تعطيل المجموعة تلقائياً» into the group and «قام بتعديل صلاحية البوت بمجموعة … تم مسح جميع بيانات المجموعة» to the developer. Both messages are now dropped; the auto-disable itself (`enable` key removal) and every other notice (activation, kick, demoted-to-member) are unchanged. 07 is sealed, so `jk_dev_notify` / `jk_dev_notify_async` / `get_bot_status` are wrapped from above (the group message is filtered by a thin client wrapper that only overrides `send_message`). Tests: `tests/test_silence_perm_notices.py`.

## 96_promote_add_links.py — promote/demote results as a blue add-bot link
Any reply/edit/`send_message` line containing «تم رفع» / «تم تنزيل» (ranks in 11, fun ranks in 06/21, admin promote/demote in 18/23/34/62, developer ranks in 16...) becomes a blue link: in a group `t.me/<bot>?startgroup=Commands&admin=…`, in a channel `t.me/<bot>?startchannel=Commands&admin=…`. `Message.reply/reply_text/edit_text/edit` and `Client.send_message` are wrapped once (same technique as 64); plain text is switched to HTML with escaping, HTML replies only have their tag-free lines linked, markdown texts pass untouched. Bank-backup upload («تم رفع نسخة»), bot-kicked notices and failures are skipped. 75's «✅ → ✨» text mapping is applied first. Tests: `tests/test_promote_add_links.py`.

## 97_bot_rights_first.py — the bot checks its own rights first
For ban / restrict / kick commands (حظر، تقييد، طرد، الغاء الحظر، رفع الحظر، الغاء التقييد، رفع القيود، مسح المحظورين، مسح المقيدين، طرد البوتات) a handler in group -1699 asks Telegram for the bot's own `can_restrict_members` (owner = yes; 5 s cache) before 03 checks the sender. If the bot lacks it (or isn't admin) and the sender is at least admin, the reply is «لا املك الصلاحيه لفعل هذا ✨» and propagation stops, so the old «انت لا تملك الصلاحيه…» never wins. Plain members keep the old reply; if Telegram doesn't answer nothing is blocked. Tests: `tests/test_bot_rights_first.py`.

## 98_mod_error_replies.py — moderation commands never fail silently
`Client.restrict_chat_member / ban_chat_member / unban_chat_member` are wrapped. When Telegram refuses (RPCError) inside a handler of a ban/restrict/kick command (same command set as 97) written by an admin or above, the command message gets a short reply — «لا املك الصلاحيه لفعل هذا ✨» (no rights), «لا يمكنني تنفيذ هذا الامر على مشرف ✨» (target is an admin the bot can't touch), «تعذر تنفيذ الامر ✨» (anything else) — and the error is re-raised so the old handler doesn't print a false success. Automatic bans (protection / anti-purge) are untouched. Tests: `tests/test_mod_error_replies.py`.

## 122_bank_menu.py — قائمة البنك لوحدها (صورة + أزرار)
أمر «البنك» / «بنك» بيفتح قائمة بصورة البوت وأزرار الأقسام (اوامر الحساب • ربح فلوس • القروض والسجن • الزرف • التحويل والتوب • المتجر والممتلكات • الاكواد والهدايا • DEV) وآخر زر أحمر `SOURCE` لقناة السورس. كل زر بيفتح شرح أوامر قسمه مع زر `رجوع` أحمر.  قائمة الاوامر الإضافية قائمة نصية بزر واحد `العوده` (من غير ازرار اقسام). الأقسام في `JK122_SECTIONS` (تعديل الشرح من هناك).

## 123_games_menu.py — قائمة الالعاب (صورة + أزرار)
أمر «العاب» / «الالعاب» بيفتح قائمة: الزواج • البنك • الالعاب. زر الالعاب بيفتح الألعاب متجمعة بالنوع (سرعة الكتابة • الحروف والكلمات • معلومات وثقافة • صور وتخمين • ذكاء وحظ • العاب جماعية • تسلية وصراحة • الاساسيات) وكل زر بيفتح شرح العابه. زر البنك بيفتح قائمة البنك. الأقسام في `JK123_GROUPS`.
