"""
Portfolio Video Compiler - Portable GUI Application
Creates showreel/portfolio videos from multiple clips
"""

import os
import sys
import random
import subprocess
import json
import tempfile
import threading
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from datetime import datetime

class PortfolioCompilerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("🎬 Portfolio Video Compiler")
        self.root.geometry("700x750")
        self.root.resizable(True, True)
        
        # Set dark theme colors
        self.colors = {
            'bg': '#1a1a2e',
            'bg_light': '#16213e',
            'accent': '#e94560',
            'accent_hover': '#ff6b6b',
            'text': '#eaeaea',
            'text_dim': '#a0a0a0',
            'success': '#4ecca3',
            'input_bg': '#0f0f1a',
            'border': '#333355'
        }
        
        self.root.configure(bg=self.colors['bg'])
        
        # Variables
        self.input_folder = tk.StringVar()
        self.output_file = tk.StringVar()
        self.randomness = tk.IntVar(value=100)  # 0-100%
        self.clip_duration = tk.DoubleVar(value=5.0)
        self.long_video_threshold = tk.IntVar(value=20)
        self.segments_per_long = tk.IntVar(value=3)
        self.target_duration = tk.IntVar(value=0)  # 0 = no limit
        self.keep_audio = tk.BooleanVar(value=True)
        self.target_resolution = tk.StringVar(value="1920x1080")
        
        self.is_processing = False
        self.video_files = []
        
        self.create_widgets()
        self.apply_styles()
        
    def apply_styles(self):
        """Apply custom styles to ttk widgets"""
        style = ttk.Style()
        style.theme_use('clam')
        
        # Configure styles
        style.configure('TFrame', background=self.colors['bg'])
        style.configure('TLabel', background=self.colors['bg'], foreground=self.colors['text'], font=('Segoe UI', 10))
        style.configure('Title.TLabel', font=('Segoe UI', 24, 'bold'), foreground=self.colors['accent'])
        style.configure('Subtitle.TLabel', font=('Segoe UI', 10), foreground=self.colors['text_dim'])
        style.configure('Section.TLabel', font=('Segoe UI', 11, 'bold'), foreground=self.colors['accent'])
        
        style.configure('TButton', font=('Segoe UI', 10))
        style.configure('Accent.TButton', font=('Segoe UI', 12, 'bold'))
        
        style.configure('TCheckbutton', background=self.colors['bg'], foreground=self.colors['text'], font=('Segoe UI', 10))
        style.configure('TRadiobutton', background=self.colors['bg'], foreground=self.colors['text'], font=('Segoe UI', 10))
        
        style.configure('TScale', background=self.colors['bg'])
        style.configure('Horizontal.TProgressbar', background=self.colors['accent'], troughcolor=self.colors['bg_light'])

    def create_widgets(self):
        # Main container with padding
        main_frame = tk.Frame(self.root, bg=self.colors['bg'])
        main_frame.pack(fill='both', expand=True, padx=20, pady=15)
        
        # Title
        title_frame = tk.Frame(main_frame, bg=self.colors['bg'])
        title_frame.pack(fill='x', pady=(0, 15))
        
        title_label = tk.Label(title_frame, text="🎬 Portfolio Video Compiler", 
                              font=('Segoe UI', 20, 'bold'), fg=self.colors['accent'], bg=self.colors['bg'])
        title_label.pack()
        
        subtitle = tk.Label(title_frame, text="Create stunning showreels from your video projects", 
                           font=('Segoe UI', 9), fg=self.colors['text_dim'], bg=self.colors['bg'])
        subtitle.pack()
        
        # Create scrollable frame
        canvas = tk.Canvas(main_frame, bg=self.colors['bg'], highlightthickness=0)
        scrollbar = ttk.Scrollbar(main_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg=self.colors['bg'])
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Mouse wheel scrolling
        def _on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        canvas.bind_all("<MouseWheel>", _on_mousewheel)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # ===== INPUT/OUTPUT SECTION =====
        self.create_section_label(scrollable_frame, "📁 INPUT / OUTPUT")
        
        io_frame = tk.Frame(scrollable_frame, bg=self.colors['bg_light'], padx=15, pady=15)
        io_frame.pack(fill='x', pady=(0, 15))
        
        # Input folder
        tk.Label(io_frame, text="Input Folder:", font=('Segoe UI', 10), 
                fg=self.colors['text'], bg=self.colors['bg_light']).grid(row=0, column=0, sticky='w', pady=5)
        
        input_entry = tk.Entry(io_frame, textvariable=self.input_folder, font=('Segoe UI', 9),
                              bg=self.colors['input_bg'], fg=self.colors['text'], insertbackground=self.colors['text'],
                              relief='flat', width=45)
        input_entry.grid(row=0, column=1, padx=10, pady=5, sticky='ew')
        
        browse_in_btn = tk.Button(io_frame, text="Browse", command=self.browse_input,
                                 bg=self.colors['accent'], fg='white', font=('Segoe UI', 9, 'bold'),
                                 relief='flat', padx=15, cursor='hand2')
        browse_in_btn.grid(row=0, column=2, pady=5)
        
        # Output file
        tk.Label(io_frame, text="Output File:", font=('Segoe UI', 10),
                fg=self.colors['text'], bg=self.colors['bg_light']).grid(row=1, column=0, sticky='w', pady=5)
        
        output_entry = tk.Entry(io_frame, textvariable=self.output_file, font=('Segoe UI', 9),
                               bg=self.colors['input_bg'], fg=self.colors['text'], insertbackground=self.colors['text'],
                               relief='flat', width=45)
        output_entry.grid(row=1, column=1, padx=10, pady=5, sticky='ew')
        
        browse_out_btn = tk.Button(io_frame, text="Browse", command=self.browse_output,
                                  bg=self.colors['accent'], fg='white', font=('Segoe UI', 9, 'bold'),
                                  relief='flat', padx=15, cursor='hand2')
        browse_out_btn.grid(row=1, column=2, pady=5)
        
        io_frame.columnconfigure(1, weight=1)
        
        # ===== CLIP SETTINGS SECTION =====
        self.create_section_label(scrollable_frame, "✂️ CLIP SETTINGS")
        
        clip_frame = tk.Frame(scrollable_frame, bg=self.colors['bg_light'], padx=15, pady=15)
        clip_frame.pack(fill='x', pady=(0, 15))
        
        # Clip duration
        row = 0
        tk.Label(clip_frame, text="Clip Duration (seconds):", font=('Segoe UI', 10),
                fg=self.colors['text'], bg=self.colors['bg_light']).grid(row=row, column=0, sticky='w', pady=8)
        
        duration_frame = tk.Frame(clip_frame, bg=self.colors['bg_light'])
        duration_frame.grid(row=row, column=1, sticky='w', padx=10)
        
        self.duration_scale = tk.Scale(duration_frame, from_=1, to=15, resolution=0.5,
                                       variable=self.clip_duration, orient='horizontal', length=200,
                                       bg=self.colors['bg_light'], fg=self.colors['text'], 
                                       highlightthickness=0, troughcolor=self.colors['input_bg'],
                                       activebackground=self.colors['accent'])
        self.duration_scale.pack(side='left')
        
        self.duration_label = tk.Label(duration_frame, text="5.0s", font=('Segoe UI', 10, 'bold'),
                                       fg=self.colors['accent'], bg=self.colors['bg_light'], width=5)
        self.duration_label.pack(side='left', padx=10)
        self.clip_duration.trace('w', lambda *args: self.duration_label.config(text=f"{self.clip_duration.get():.1f}s"))
        
        # Long video threshold
        row += 1
        tk.Label(clip_frame, text="Long Video Threshold (sec):", font=('Segoe UI', 10),
                fg=self.colors['text'], bg=self.colors['bg_light']).grid(row=row, column=0, sticky='w', pady=8)
        
        threshold_frame = tk.Frame(clip_frame, bg=self.colors['bg_light'])
        threshold_frame.grid(row=row, column=1, sticky='w', padx=10)
        
        self.threshold_scale = tk.Scale(threshold_frame, from_=10, to=60, resolution=5,
                                        variable=self.long_video_threshold, orient='horizontal', length=200,
                                        bg=self.colors['bg_light'], fg=self.colors['text'],
                                        highlightthickness=0, troughcolor=self.colors['input_bg'],
                                        activebackground=self.colors['accent'])
        self.threshold_scale.pack(side='left')
        
        self.threshold_label = tk.Label(threshold_frame, text="20s", font=('Segoe UI', 10, 'bold'),
                                        fg=self.colors['accent'], bg=self.colors['bg_light'], width=5)
        self.threshold_label.pack(side='left', padx=10)
        self.long_video_threshold.trace('w', lambda *args: self.threshold_label.config(text=f"{self.long_video_threshold.get()}s"))
        
        # Segments per long video
        row += 1
        tk.Label(clip_frame, text="Segments per Long Video:", font=('Segoe UI', 10),
                fg=self.colors['text'], bg=self.colors['bg_light']).grid(row=row, column=0, sticky='w', pady=8)
        
        segments_frame = tk.Frame(clip_frame, bg=self.colors['bg_light'])
        segments_frame.grid(row=row, column=1, sticky='w', padx=10)
        
        self.segments_scale = tk.Scale(segments_frame, from_=1, to=10, resolution=1,
                                       variable=self.segments_per_long, orient='horizontal', length=200,
                                       bg=self.colors['bg_light'], fg=self.colors['text'],
                                       highlightthickness=0, troughcolor=self.colors['input_bg'],
                                       activebackground=self.colors['accent'])
        self.segments_scale.pack(side='left')
        
        self.segments_label = tk.Label(segments_frame, text="3", font=('Segoe UI', 10, 'bold'),
                                       fg=self.colors['accent'], bg=self.colors['bg_light'], width=5)
        self.segments_label.pack(side='left', padx=10)
        self.segments_per_long.trace('w', lambda *args: self.segments_label.config(text=f"{self.segments_per_long.get()}"))
        
        # ===== RANDOMNESS SECTION =====
        self.create_section_label(scrollable_frame, "🎲 RANDOMNESS")
        
        random_frame = tk.Frame(scrollable_frame, bg=self.colors['bg_light'], padx=15, pady=15)
        random_frame.pack(fill='x', pady=(0, 15))
        
        tk.Label(random_frame, text="Shuffle Intensity:", font=('Segoe UI', 10),
                fg=self.colors['text'], bg=self.colors['bg_light']).grid(row=0, column=0, sticky='w', pady=8)
        
        random_inner = tk.Frame(random_frame, bg=self.colors['bg_light'])
        random_inner.grid(row=0, column=1, sticky='w', padx=10)
        
        self.random_scale = tk.Scale(random_inner, from_=0, to=100, resolution=10,
                                     variable=self.randomness, orient='horizontal', length=200,
                                     bg=self.colors['bg_light'], fg=self.colors['text'],
                                     highlightthickness=0, troughcolor=self.colors['input_bg'],
                                     activebackground=self.colors['accent'])
        self.random_scale.pack(side='left')
        
        self.random_label = tk.Label(random_inner, text="100%", font=('Segoe UI', 10, 'bold'),
                                     fg=self.colors['accent'], bg=self.colors['bg_light'], width=5)
        self.random_label.pack(side='left', padx=10)
        self.randomness.trace('w', lambda *args: self.update_random_label())
        
        # Randomness description
        self.random_desc = tk.Label(random_frame, text="100% = Fully random | 0% = Keep original order",
                                   font=('Segoe UI', 9), fg=self.colors['text_dim'], bg=self.colors['bg_light'])
        self.random_desc.grid(row=1, column=0, columnspan=2, sticky='w', pady=(0, 5))
        
        # ===== OUTPUT SETTINGS SECTION =====
        self.create_section_label(scrollable_frame, "📺 OUTPUT SETTINGS")
        
        output_frame = tk.Frame(scrollable_frame, bg=self.colors['bg_light'], padx=15, pady=15)
        output_frame.pack(fill='x', pady=(0, 15))
        
        # Target duration
        tk.Label(output_frame, text="Target Duration (0 = no limit):", font=('Segoe UI', 10),
                fg=self.colors['text'], bg=self.colors['bg_light']).grid(row=0, column=0, sticky='w', pady=8)
        
        target_frame = tk.Frame(output_frame, bg=self.colors['bg_light'])
        target_frame.grid(row=0, column=1, sticky='w', padx=10)
        
        self.target_scale = tk.Scale(target_frame, from_=0, to=300, resolution=10,
                                     variable=self.target_duration, orient='horizontal', length=200,
                                     bg=self.colors['bg_light'], fg=self.colors['text'],
                                     highlightthickness=0, troughcolor=self.colors['input_bg'],
                                     activebackground=self.colors['accent'])
        self.target_scale.pack(side='left')
        
        self.target_label = tk.Label(target_frame, text="No limit", font=('Segoe UI', 10, 'bold'),
                                     fg=self.colors['accent'], bg=self.colors['bg_light'], width=8)
        self.target_label.pack(side='left', padx=10)
        self.target_duration.trace('w', lambda *args: self.update_target_label())
        
        # Resolution
        tk.Label(output_frame, text="Output Resolution:", font=('Segoe UI', 10),
                fg=self.colors['text'], bg=self.colors['bg_light']).grid(row=1, column=0, sticky='w', pady=8)
        
        res_frame = tk.Frame(output_frame, bg=self.colors['bg_light'])
        res_frame.grid(row=1, column=1, sticky='w', padx=10)
        
        resolutions = ["1920x1080", "1280x720", "3840x2160", "1080x1920", "1080x1080"]
        res_combo = ttk.Combobox(res_frame, textvariable=self.target_resolution, values=resolutions, 
                                 state='readonly', width=15, font=('Segoe UI', 10))
        res_combo.pack(side='left')
        
        # Audio option
        tk.Label(output_frame, text="Audio:", font=('Segoe UI', 10),
                fg=self.colors['text'], bg=self.colors['bg_light']).grid(row=2, column=0, sticky='w', pady=8)
        
        audio_frame = tk.Frame(output_frame, bg=self.colors['bg_light'])
        audio_frame.grid(row=2, column=1, sticky='w', padx=10)
        
        audio_check = tk.Checkbutton(audio_frame, text="Keep original audio", variable=self.keep_audio,
                                     bg=self.colors['bg_light'], fg=self.colors['text'],
                                     selectcolor=self.colors['input_bg'], activebackground=self.colors['bg_light'],
                                     font=('Segoe UI', 10))
        audio_check.pack(side='left')
        
        # ===== PROGRESS SECTION =====
        progress_frame = tk.Frame(scrollable_frame, bg=self.colors['bg'], pady=10)
        progress_frame.pack(fill='x', pady=(10, 5))
        
        self.progress_var = tk.DoubleVar(value=0)
        self.progress_bar = ttk.Progressbar(progress_frame, variable=self.progress_var, 
                                            maximum=100, length=400, mode='determinate')
        self.progress_bar.pack(fill='x', pady=5)
        
        self.status_label = tk.Label(progress_frame, text="Ready to compile", 
                                    font=('Segoe UI', 10), fg=self.colors['text_dim'], bg=self.colors['bg'])
        self.status_label.pack()
        
        # ===== ACTION BUTTONS =====
        btn_frame = tk.Frame(scrollable_frame, bg=self.colors['bg'], pady=15)
        btn_frame.pack(fill='x')
        
        self.scan_btn = tk.Button(btn_frame, text="📂 Scan Videos", command=self.scan_videos,
                                 bg=self.colors['bg_light'], fg=self.colors['text'], 
                                 font=('Segoe UI', 11, 'bold'), relief='flat', padx=25, pady=10,
                                 cursor='hand2')
        self.scan_btn.pack(side='left', padx=5)
        
        self.compile_btn = tk.Button(btn_frame, text="🎬 COMPILE VIDEO", command=self.start_compile,
                                    bg=self.colors['accent'], fg='white', 
                                    font=('Segoe UI', 12, 'bold'), relief='flat', padx=30, pady=12,
                                    cursor='hand2')
        self.compile_btn.pack(side='left', padx=20)
        
        self.open_btn = tk.Button(btn_frame, text="📁 Open Output", command=self.open_output_folder,
                                 bg=self.colors['bg_light'], fg=self.colors['text'],
                                 font=('Segoe UI', 11, 'bold'), relief='flat', padx=25, pady=10,
                                 cursor='hand2')
        self.open_btn.pack(side='left', padx=5)
        
        # Video list
        list_frame = tk.Frame(scrollable_frame, bg=self.colors['bg'])
        list_frame.pack(fill='both', expand=True, pady=10)
        
        tk.Label(list_frame, text="Detected Videos:", font=('Segoe UI', 10, 'bold'),
                fg=self.colors['text'], bg=self.colors['bg']).pack(anchor='w')
        
        self.video_listbox = tk.Listbox(list_frame, height=6, font=('Consolas', 9),
                                        bg=self.colors['input_bg'], fg=self.colors['text'],
                                        selectbackground=self.colors['accent'], relief='flat')
        self.video_listbox.pack(fill='both', expand=True, pady=5)
        
    def create_section_label(self, parent, text):
        """Create a styled section header"""
        frame = tk.Frame(parent, bg=self.colors['bg'])
        frame.pack(fill='x', pady=(10, 5))
        
        label = tk.Label(frame, text=text, font=('Segoe UI', 11, 'bold'),
                        fg=self.colors['accent'], bg=self.colors['bg'])
        label.pack(side='left')
        
        # Separator line
        sep = tk.Frame(frame, bg=self.colors['border'], height=1)
        sep.pack(side='left', fill='x', expand=True, padx=10, pady=8)
        
    def update_random_label(self):
        val = self.randomness.get()
        self.random_label.config(text=f"{val}%")
        
    def update_target_label(self):
        val = self.target_duration.get()
        if val == 0:
            self.target_label.config(text="No limit")
        else:
            mins = val // 60
            secs = val % 60
            if mins > 0:
                self.target_label.config(text=f"{mins}m {secs}s")
            else:
                self.target_label.config(text=f"{secs}s")
                
    def browse_input(self):
        folder = filedialog.askdirectory(title="Select Input Folder")
        if folder:
            self.input_folder.set(folder)
            self.scan_videos()
            
    def browse_output(self):
        file = filedialog.asksaveasfilename(
            title="Save Output Video As",
            defaultextension=".mp4",
            filetypes=[("MP4 Video", "*.mp4"), ("All Files", "*.*")]
        )
        if file:
            self.output_file.set(file)
            
    def scan_videos(self):
        folder = self.input_folder.get()
        if not folder or not os.path.exists(folder):
            messagebox.showerror("Error", "Please select a valid input folder")
            return
            
        extensions = ('.mp4', '.mov', '.avi', '.mkv', '.webm', '.m4v')
        self.video_files = [f for f in os.listdir(folder) if f.lower().endswith(extensions)]
        
        self.video_listbox.delete(0, tk.END)
        for vf in self.video_files:
            self.video_listbox.insert(tk.END, f"  📹 {vf}")
            
        self.status_label.config(text=f"Found {len(self.video_files)} video files")
        
        if not self.output_file.get():
            default_output = os.path.join(folder, f"portfolio_{datetime.now().strftime('%Y%m%d_%H%M%S')}.mp4")
            self.output_file.set(default_output)
            
    def start_compile(self):
        if self.is_processing:
            return
            
        if not self.input_folder.get() or not os.path.exists(self.input_folder.get()):
            messagebox.showerror("Error", "Please select a valid input folder")
            return
            
        if not self.output_file.get():
            messagebox.showerror("Error", "Please select an output file location")
            return
            
        if not self.video_files:
            self.scan_videos()
            if not self.video_files:
                messagebox.showerror("Error", "No video files found in input folder")
                return
        
        self.is_processing = True
        self.compile_btn.config(state='disabled', text="Processing...")
        
        # Run in background thread
        thread = threading.Thread(target=self.compile_video)
        thread.daemon = True
        thread.start()
        
    def compile_video(self):
        try:
            self.process_videos()
        except Exception as e:
            self.root.after(0, lambda: messagebox.showerror("Error", f"Compilation failed:\n{str(e)}"))
        finally:
            self.root.after(0, self.finish_compile)
            
    def finish_compile(self):
        self.is_processing = False
        self.compile_btn.config(state='normal', text="🎬 COMPILE VIDEO")
        
    def update_status(self, text):
        self.root.after(0, lambda: self.status_label.config(text=text))
        
    def update_progress(self, value):
        self.root.after(0, lambda: self.progress_var.set(value))
        
    def get_video_info(self, video_path):
        """Get video duration using ffprobe"""
        cmd = [
            'ffprobe', '-v', 'quiet', '-print_format', 'json',
            '-show_format', '-show_streams', video_path
        ]
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30,
                                   creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == 'win32' else 0)
            data = json.loads(result.stdout)
            duration = float(data['format']['duration'])
            
            for stream in data['streams']:
                if stream['codec_type'] == 'video':
                    return duration, stream['width'], stream['height']
            return duration, None, None
        except:
            return None, None, None
            
    def get_random_segments(self, clip_duration, segment_duration, num_segments):
        """Get multiple non-overlapping random segments"""
        if clip_duration <= segment_duration:
            return [0]
            
        max_possible = int(clip_duration / segment_duration)
        num_segments = min(num_segments, max_possible)
        
        zone_duration = clip_duration / num_segments
        segments = []
        
        for i in range(num_segments):
            zone_start = i * zone_duration
            zone_end = (i + 1) * zone_duration - segment_duration
            
            if zone_end <= zone_start:
                zone_end = zone_start
                
            start = random.uniform(
                zone_start + min(0.5, zone_duration * 0.1),
                max(zone_start + 0.5, zone_end)
            )
            start = min(start, clip_duration - segment_duration)
            start = max(0, start)
            segments.append(start)
            
        return segments
        
    def process_single_video(self, input_path, output_path, start_time=0, duration=None):
        """Process a single video segment"""
        res = self.target_resolution.get().split('x')
        width, height = int(res[0]), int(res[1])
        
        filter_complex = f"scale={width}:{height}:force_original_aspect_ratio=decrease,pad={width}:{height}:(ow-iw)/2:(oh-ih)/2:black,fps=30,format=yuv420p"
        
        cmd = ['ffmpeg', '-y']
        
        if start_time > 0:
            cmd.extend(['-ss', str(start_time)])
            
        cmd.extend(['-i', input_path])
        
        if duration:
            cmd.extend(['-t', str(duration)])
            
        cmd.extend(['-vf', filter_complex, '-c:v', 'libx264', '-preset', 'fast', '-crf', '23'])
        
        if self.keep_audio.get():
            cmd.extend(['-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-ac', '2'])
        else:
            cmd.extend(['-an'])
            
        cmd.append(output_path)
        
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=300,
                               creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == 'win32' else 0)
        return result.returncode == 0
        
    def process_videos(self):
        input_folder = self.input_folder.get()
        output_file = self.output_file.get()
        clip_duration = self.clip_duration.get()
        threshold = self.long_video_threshold.get()
        num_segments = self.segments_per_long.get()
        randomness = self.randomness.get()
        target_dur = self.target_duration.get()
        
        video_paths = [os.path.join(input_folder, f) for f in self.video_files]
        
        # Apply randomness to file order
        if randomness > 0:
            # Partial shuffle based on randomness level
            if randomness == 100:
                random.shuffle(video_paths)
            else:
                # Swap pairs based on randomness percentage
                num_swaps = int(len(video_paths) * (randomness / 100))
                for _ in range(num_swaps):
                    i, j = random.sample(range(len(video_paths)), 2)
                    video_paths[i], video_paths[j] = video_paths[j], video_paths[i]
        
        temp_dir = tempfile.mkdtemp(prefix="portfolio_")
        processed_files = []
        clip_counter = 0
        total_duration = 0
        
        total_videos = len(video_paths)
        
        for i, video_path in enumerate(video_paths):
            # Check target duration limit
            if target_dur > 0 and total_duration >= target_dur:
                self.update_status(f"Target duration reached ({target_dur}s)")
                break
                
            filename = os.path.basename(video_path)
            progress = ((i + 1) / total_videos) * 80
            self.update_progress(progress)
            self.update_status(f"Processing [{i+1}/{total_videos}]: {filename}")
            
            duration, width, height = self.get_video_info(video_path)
            
            if duration is None:
                continue
                
            # Determine segments
            if duration <= clip_duration * 1.5:
                # Very short: use full
                segments = [(0, None)]
            elif duration <= threshold:
                # Medium: one cut
                max_start = duration - clip_duration
                start = random.uniform(duration * 0.1, max(duration * 0.1, max_start * 0.5))
                segments = [(start, clip_duration)]
            else:
                # Long: multiple segments
                starts = self.get_random_segments(duration, clip_duration, num_segments)
                segments = [(s, clip_duration) for s in starts]
                
            # Process each segment
            for start_time, seg_duration in segments:
                # Check duration limit
                if target_dur > 0:
                    remaining = target_dur - total_duration
                    if remaining <= 0:
                        break
                    if seg_duration and seg_duration > remaining:
                        seg_duration = remaining
                        
                temp_output = os.path.join(temp_dir, f"clip_{clip_counter:04d}.mp4")
                
                if self.process_single_video(video_path, temp_output, start_time, seg_duration):
                    # Get actual duration of processed clip
                    actual_dur, _, _ = self.get_video_info(temp_output)
                    if actual_dur:
                        total_duration += actual_dur
                    processed_files.append(temp_output)
                    clip_counter += 1
                    
        if not processed_files:
            raise Exception("No clips were processed successfully")
            
        # Shuffle all segments again based on randomness
        if randomness > 0:
            if randomness == 100:
                random.shuffle(processed_files)
            else:
                num_swaps = int(len(processed_files) * (randomness / 100))
                for _ in range(num_swaps):
                    if len(processed_files) >= 2:
                        i, j = random.sample(range(len(processed_files)), 2)
                        processed_files[i], processed_files[j] = processed_files[j], processed_files[i]
                        
        self.update_status(f"Combining {len(processed_files)} clips...")
        self.update_progress(85)
        
        # Create concat file
        concat_file = os.path.join(temp_dir, "concat_list.txt")
        with open(concat_file, 'w', encoding='utf-8') as f:
            for clip_path in processed_files:
                escaped_path = clip_path.replace("\\", "/")
                f.write(f"file '{escaped_path}'\n")
                
        # Concatenate
        concat_cmd = ['ffmpeg', '-y', '-f', 'concat', '-safe', '0', '-i', concat_file,
                     '-c:v', 'libx264', '-preset', 'medium', '-crf', '20']
        
        if self.keep_audio.get():
            concat_cmd.extend(['-c:a', 'aac', '-b:a', '192k'])
        else:
            concat_cmd.extend(['-an'])
            
        concat_cmd.append(output_file)
        
        result = subprocess.run(concat_cmd, capture_output=True, text=True,
                               creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == 'win32' else 0)
        
        self.update_progress(95)
        
        # Cleanup
        for f in processed_files:
            try:
                os.remove(f)
            except:
                pass
        try:
            os.remove(concat_file)
            os.rmdir(temp_dir)
        except:
            pass
            
        if result.returncode == 0:
            # Get final info
            final_dur, _, _ = self.get_video_info(output_file)
            mins = int(final_dur // 60) if final_dur else 0
            secs = int(final_dur % 60) if final_dur else 0
            
            self.update_progress(100)
            self.update_status(f"✅ Complete! {len(processed_files)} clips, {mins}m {secs}s")
            
            self.root.after(0, lambda: messagebox.showinfo("Success", 
                f"Portfolio video created!\n\nClips: {len(processed_files)}\nDuration: {mins}m {secs}s\n\nSaved to:\n{output_file}"))
        else:
            raise Exception(f"FFmpeg error: {result.stderr}")
            
    def open_output_folder(self):
        output = self.output_file.get()
        if output and os.path.exists(os.path.dirname(output)):
            os.startfile(os.path.dirname(output))
        elif self.input_folder.get():
            os.startfile(self.input_folder.get())


def main():
    root = tk.Tk()
    
    # Set icon if available
    try:
        root.iconbitmap(default='')
    except:
        pass
        
    app = PortfolioCompilerApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()

