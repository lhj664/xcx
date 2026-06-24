import csv
import json
from datetime import date
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, ttk


APP_TITLE = "AI 使用情况小调查"
DATA_FILE = Path(__file__).with_name("ai_survey_data.json")
LEGACY_DATA_FILE = Path(__file__).with_name("ai_usage_data.json")


class AIUsageApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(APP_TITLE)
        self.geometry("1100x720")
        self.minsize(980, 640)

        self.records = []
        self._build_style()
        self._build_ui()
        self._load_data()
        self._refresh_view()

    def _build_style(self):
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        self.configure(bg="#0f172a")
        style.configure("App.TFrame", background="#0f172a")
        style.configure("Card.TFrame", background="#111827")
        style.configure("Title.TLabel", background="#0f172a", foreground="#f8fafc", font=("Microsoft YaHei UI", 20, "bold"))
        style.configure("SubTitle.TLabel", background="#0f172a", foreground="#94a3b8", font=("Microsoft YaHei UI", 10))
        style.configure("CardTitle.TLabel", background="#111827", foreground="#e5e7eb", font=("Microsoft YaHei UI", 11, "bold"))
        style.configure("StatValue.TLabel", background="#111827", foreground="#f8fafc", font=("Microsoft YaHei UI", 18, "bold"))
        style.configure("StatLabel.TLabel", background="#111827", foreground="#94a3b8", font=("Microsoft YaHei UI", 9))
        style.configure("Accent.TButton", font=("Microsoft YaHei UI", 10, "bold"), padding=(12, 8))
        style.configure("TButton", font=("Microsoft YaHei UI", 10), padding=(10, 6))
        style.configure("TEntry", padding=6)
        style.configure("Treeview", rowheight=28, font=("Microsoft YaHei UI", 10))
        style.configure("Treeview.Heading", font=("Microsoft YaHei UI", 10, "bold"))

    def _build_ui(self):
        outer = ttk.Frame(self, style="App.TFrame", padding=18)
        outer.pack(fill="both", expand=True)

        header = ttk.Frame(outer, style="App.TFrame")
        header.pack(fill="x", pady=(0, 16))

        ttk.Label(header, text="AI 使用情况小调查", style="Title.TLabel").pack(anchor="w")
        ttk.Label(
            header,
            text="面向普通用户的 AI 使用情况小调查，支持匿名填写，记录你平时怎么用 AI，并自动生成统计概览。",
            style="SubTitle.TLabel",
        ).pack(anchor="w", pady=(4, 0))

        content = ttk.Frame(outer, style="App.TFrame")
        content.pack(fill="both", expand=True)
        content.columnconfigure(0, weight=3)
        content.columnconfigure(1, weight=5)
        content.rowconfigure(1, weight=1)

        self.stats_frame = ttk.Frame(content, style="App.TFrame")
        self.stats_frame.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 16))
        for index in range(4):
            self.stats_frame.columnconfigure(index, weight=1)

        self.stat_cards = {}
        self._create_stat_card(self.stats_frame, 0, "填写份数", "0 份")
        self._create_stat_card(self.stats_frame, 1, "累计时长", "0.0 小时")
        self._create_stat_card(self.stats_frame, 2, "涉及工具", "0 个")
        self._create_stat_card(self.stats_frame, 3, "平均满意度", "0.0 / 5")

        form_card = ttk.Frame(content, style="Card.TFrame", padding=16)
        form_card.grid(row=1, column=0, sticky="nsew", padx=(0, 12))
        form_card.columnconfigure(1, weight=1)

        ttk.Label(form_card, text="填写问卷", style="CardTitle.TLabel").grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 12))
        ttk.Label(form_card, text="不用注册，填完直接提交；愿意的话，也可以只填你想分享的内容。", style="StatLabel.TLabel", wraplength=420).grid(row=1, column=0, columnspan=2, sticky="w", pady=(0, 10))

        self.inputs = {}
        fields = [
            ("date", "日期 (YYYY-MM-DD)", date.today().isoformat()),
            ("tool", "你常用的 AI 工具（如 ChatGPT、豆包、Kimi）", "ChatGPT"),
            ("scenario", "你通常用 AI 做什么", "写作 / 学习 / 办公"),
            ("minutes", "每次大概用多久（分钟）", "30"),
            ("prompts", "大概问了几次", "5"),
            ("rating", "你觉得有多满意（1-5）", "4"),
            ("notes", "你想补充的话", ""),
        ]

        row = 1
        for key, label_text, default_value in fields:
            ttk.Label(form_card, text=label_text, style="CardTitle.TLabel").grid(row=row, column=0, sticky="w", pady=6)
            entry = ttk.Entry(form_card)
            entry.insert(0, default_value)
            entry.grid(row=row, column=1, sticky="ew", pady=6)
            self.inputs[key] = entry
            row += 1

        button_row = ttk.Frame(form_card, style="Card.TFrame")
        button_row.grid(row=row, column=0, columnspan=2, sticky="ew", pady=(12, 0))
        button_row.columnconfigure((0, 1, 2), weight=1)

        ttk.Button(button_row, text="提交", style="Accent.TButton", command=self.add_record).grid(row=0, column=0, sticky="ew", padx=(0, 8))
        ttk.Button(button_row, text="删除选中", command=self.delete_selected).grid(row=0, column=1, sticky="ew", padx=4)
        ttk.Button(button_row, text="导出结果", command=self.export_csv).grid(row=0, column=2, sticky="ew", padx=(8, 0))

        list_card = ttk.Frame(content, style="Card.TFrame", padding=16)
        list_card.grid(row=1, column=1, sticky="nsew")
        list_card.columnconfigure(0, weight=1)
        list_card.rowconfigure(1, weight=1)

        ttk.Label(list_card, text="调查结果", style="CardTitle.TLabel").grid(row=0, column=0, sticky="w", pady=(0, 12))

        columns = ("date", "tool", "scenario", "minutes", "prompts", "rating", "notes")
        self.tree = ttk.Treeview(list_card, columns=columns, show="headings", selectmode="extended")
        headings = {
            "date": "日期",
            "tool": "工具",
            "scenario": "用途",
            "minutes": "分钟",
            "prompts": "提问",
            "rating": "满意度",
            "notes": "补充",
        }
        widths = {"date": 110, "tool": 130, "scenario": 180, "minutes": 70, "prompts": 70, "rating": 70, "notes": 260}
        for column in columns:
            self.tree.heading(column, text=headings[column])
            self.tree.column(column, width=widths[column], anchor="w", stretch=column == "notes")

        scrollbar = ttk.Scrollbar(list_card, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.grid(row=1, column=0, sticky="nsew")
        scrollbar.grid(row=1, column=1, sticky="ns")

        self.tree.bind("<Double-1>", lambda event: self._show_selected_detail())

        detail_card = ttk.Frame(content, style="Card.TFrame", padding=16)
        detail_card.grid(row=2, column=0, columnspan=2, sticky="ew", pady=(16, 0))
        detail_card.columnconfigure(0, weight=1)

        ttk.Label(detail_card, text="提示", style="CardTitle.TLabel").pack(anchor="w")
        self.tip_var = tk.StringVar(value="双击列表中的任意一条结果，查看完整信息和统计概览。")
        ttk.Label(detail_card, textvariable=self.tip_var, style="StatLabel.TLabel", wraplength=1000).pack(anchor="w", pady=(8, 0))

    def _create_stat_card(self, parent, column, title, value):
        card = ttk.Frame(parent, style="Card.TFrame", padding=16)
        card.grid(row=0, column=column, sticky="nsew", padx=6)
        ttk.Label(card, text=title, style="StatLabel.TLabel").pack(anchor="w")
        value_label = ttk.Label(card, text=value, style="StatValue.TLabel")
        value_label.pack(anchor="w", pady=(8, 0))
        self.stat_cards[title] = value_label

    def _load_data(self):
        if not DATA_FILE.exists():
            if LEGACY_DATA_FILE.exists():
                self._load_legacy_data()
                self._save_data()
                return
            self.records = []
            return
        try:
            with DATA_FILE.open("r", encoding="utf-8") as file:
                data = json.load(file)
            self.records = data if isinstance(data, list) else []
        except (OSError, json.JSONDecodeError):
            self.records = []

    def _save_data(self):
        with DATA_FILE.open("w", encoding="utf-8") as file:
            json.dump(self.records, file, ensure_ascii=False, indent=2)

    def _load_legacy_data(self):
        try:
            with LEGACY_DATA_FILE.open("r", encoding="utf-8") as file:
                data = json.load(file)
            self.records = data if isinstance(data, list) else []
        except (OSError, json.JSONDecodeError):
            self.records = []

    def _refresh_view(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        total_minutes = 0
        tools = set()
        total_rating = 0

        for index, record in enumerate(self.records):
            total_minutes += int(record.get("minutes", 0) or 0)
            tools.add(record.get("tool", ""))
            total_rating += float(record.get("rating", 0) or 0)
            values = (
                record.get("date", ""),
                record.get("tool", ""),
                record.get("scenario", ""),
                record.get("minutes", ""),
                record.get("prompts", ""),
                record.get("rating", ""),
                record.get("notes", ""),
            )
            self.tree.insert("", "end", iid=str(index), values=values)

        count = len(self.records)
        avg_rating = total_rating / count if count else 0
        total_hours = total_minutes / 60

        self.stat_cards["填写份数"].configure(text=f"{count} 份")
        self.stat_cards["累计时长"].configure(text=f"{total_hours:.1f} 小时")
        self.stat_cards["涉及工具"].configure(text=f"{len([tool for tool in tools if tool])} 个")
        self.stat_cards["平均满意度"].configure(text=f"{avg_rating:.1f} / 5")

        if count:
            latest = self.records[-1]
            self.tip_var.set(
                f"最新结果：{latest.get('date', '')} 的受访者常用 {latest.get('tool', '')} 处理 {latest.get('scenario', '')}，单次约 {latest.get('minutes', '')} 分钟。"
            )
        else:
            self.tip_var.set("还没有调查结果，先在左侧填一份吧。")

    def _collect_form_data(self):
        date_text = self.inputs["date"].get().strip()
        tool = self.inputs["tool"].get().strip()
        scenario = self.inputs["scenario"].get().strip()
        minutes_text = self.inputs["minutes"].get().strip()
        prompts_text = self.inputs["prompts"].get().strip()
        rating_text = self.inputs["rating"].get().strip()
        notes = self.inputs["notes"].get().strip()

        if not date_text or not tool or not scenario:
            raise ValueError("日期、工具和用途不能为空。")

        try:
            minutes = int(minutes_text)
            prompts = int(prompts_text)
            rating = float(rating_text)
        except ValueError as error:
            raise ValueError("分钟、提问次数和满意度必须是数字。") from error

        if minutes < 0 or prompts < 0:
            raise ValueError("分钟和提问次数不能为负数。")
        if rating < 1 or rating > 5:
            raise ValueError("满意度必须在 1 到 5 之间。")

        return {
            "date": date_text,
            "tool": tool,
            "scenario": scenario,
            "minutes": minutes,
            "prompts": prompts,
            "rating": rating,
            "notes": notes,
        }

    def add_record(self):
        try:
            record = self._collect_form_data()
        except ValueError as error:
            messagebox.showerror("输入错误", str(error))
            return

        self.records.append(record)
        self._save_data()
        self._refresh_view()
        self.tip_var.set(f"已提交一份关于 {record['tool']} 的调查。")

    def delete_selected(self):
        selected = list(self.tree.selection())
        if not selected:
            messagebox.showinfo("提示", "请先选择要删除的结果。")
            return

        if not messagebox.askyesno("确认删除", f"确定要删除选中的 {len(selected)} 条结果吗？"):
            return

        indexes = sorted((int(item) for item in selected), reverse=True)
        for index in indexes:
            if 0 <= index < len(self.records):
                self.records.pop(index)

        self._save_data()
        self._refresh_view()

    def export_csv(self):
        if not self.records:
            messagebox.showinfo("提示", "当前没有可导出的调查结果。")
            return

        save_path = filedialog.asksaveasfilename(
            title="导出结果",
            defaultextension=".csv",
            filetypes=[("CSV 文件", "*.csv")],
            initialfile="ai_survey_results.csv",
        )
        if not save_path:
            return

        with open(save_path, "w", newline="", encoding="utf-8-sig") as file:
            writer = csv.DictWriter(
                file,
                fieldnames=["date", "tool", "scenario", "minutes", "prompts", "rating", "notes"],
            )
            writer.writeheader()
            writer.writerows(self.records)

        messagebox.showinfo("导出成功", f"已导出到：{save_path}")

    def _show_selected_detail(self):
        selected = self.tree.selection()
        if not selected:
            return
        index = int(selected[0])
        if not (0 <= index < len(self.records)):
            return
        record = self.records[index]
        self.tip_var.set(
            f"{record.get('date', '')} | {record.get('tool', '')} | {record.get('scenario', '')} | {record.get('minutes', '')} 分钟 | {record.get('prompts', '')} 次提问 | 评分 {record.get('rating', '')}"
        )
        notes = record.get("notes", "") or "无补充"
        messagebox.showinfo("结果详情", f"日期：{record.get('date', '')}\n工具：{record.get('tool', '')}\n用途：{record.get('scenario', '')}\n分钟：{record.get('minutes', '')}\n提问次数：{record.get('prompts', '')}\n满意度：{record.get('rating', '')}\n补充：{notes}")


if __name__ == "__main__":
    app = AIUsageApp()
    app.mainloop()