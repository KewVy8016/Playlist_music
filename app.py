import streamlit as st

# --- Song Class ---
class Song:
    def __init__(self, title, artist, audio_bytes=None):
        self.title = title
        self.artist = artist
        self.audio_bytes = audio_bytes
        self.next_song = None

    def __str__(self):
        return f"{self.title} by {self.artist}"

# --- MusicPlaylist Class (Linked List) ---
class MusicPlaylist:
    def __init__(self):
        self.head = None
        self.current_song = None
        self.length = 0

    def add_song(self, title, artist, audio_bytes=None):
        new_song = Song(title, artist, audio_bytes)
        if self.head is None:
            self.head = new_song
            self.current_song = new_song
        else:
            current = self.head
            while current.next_song:
                current = current.next_song
            current.next_song = new_song
        self.length += 1
        st.success(f"เพิ่มเพลง '{title}' เรียบร้อย!")

    def display_playlist(self):
        if self.head is None:
            return []
        playlist_songs = []
        current = self.head
        count = 1
        while current:
            pointer = "▶️ " if current == self.current_song else "  "
            playlist_songs.append(f"{pointer}{count}. {current.title} - {current.artist}")
            current = current.next_song
            count += 1
        return playlist_songs

    def play_current_song(self):
        if self.current_song:
            st.info(f"กำลังเล่น: {self.current_song}")
            if self.current_song.audio_bytes:
                st.audio(self.current_song.audio_bytes)
            else:
                st.warning("เพลงนี้ไม่มีไฟล์เสียง (กรุณาอัปโหลดไฟล์ MP3)")
        else:
            st.warning("ยังไม่มีเพลงในรายการ")

    def next_song(self):
        if self.current_song and self.current_song.next_song:
            self.current_song = self.current_song.next_song
        else:
            st.warning("ไม่มีเพลงถัดไป")

    def prev_song(self):
        if self.head is None or self.current_song == self.head:
            st.warning("อยู่ที่เพลงแรกแล้ว")
            return
        current = self.head
        while current.next_song != self.current_song:
            current = current.next_song
        self.current_song = current

    def delete_song(self, title):
        if self.head is None: return
        if self.head.title == title:
            if self.current_song == self.head:
                self.current_song = self.head.next_song
            self.head = self.head.next_song
            self.length -= 1
            return
        current = self.head
        prev = None
        while current and current.title != title:
            prev = current
            current = current.next_song
        if current:
            if self.current_song == current:
                self.current_song = current.next_song if current.next_song else prev
            prev.next_song = current.next_song
            self.length -= 1

# --- Streamlit UI Layout ---
st.set_page_config(page_title="Music Player", page_icon="🎵")
st.title("🎵 ระบบเล่นเพลง (Linked List Music Player)")

if 'playlist' not in st.session_state:
    st.session_state.playlist = MusicPlaylist()

# --- 1. ส่วนการเพิ่มเพลง ---
st.subheader("➕ เพิ่มเพลงใหม่")

# File uploader สำหรับเลือกหลายไฟล์
uploaded_files = st.file_uploader(
    "เลือกไฟล์เพลง (MP3, WAV, OGG) - สามารถเลือกหลายไฟล์พร้อมกันได้",
    type=["mp3", "wav", "ogg"],
    accept_multiple_files=True
)

# แสดงไฟล์ที่ upload พร้อม checkbox
if uploaded_files:
    st.markdown("**เลือกไฟล์ที่ต้องการเพิ่มเข้า Playlist:**")
    
    selected_files = []
    for idx, file in enumerate(uploaded_files):
        col1, col2, col3 = st.columns([0.5, 2, 4])
        
        with col1:
            is_selected = st.checkbox("", key=f"check_{idx}", value=True, label_visibility="collapsed")
        
        with col2:
            st.write(f"🎵 {file.name}")
        
        with col3:
            subcol1, subcol2 = st.columns(2)
            with subcol1:
                custom_title = st.text_input(
                    "ชื่อเพลง",
                    value="",
                    key=f"title_{idx}",
                    label_visibility="collapsed",
                    placeholder="ชื่อเพลง (บังคับ)"
                )
            with subcol2:
                custom_artist = st.text_input(
                    "ศิลปิน",
                    value="",
                    key=f"artist_{idx}",
                    label_visibility="collapsed",
                    placeholder="ชื่อศิลปิน (บังคับ)"
                )
        
        if is_selected:
            selected_files.append({
                'file': file,
                'title': custom_title,
                'artist': custom_artist
            })
    
    # ปุ่มเพิ่มเพลงที่เลือก
    if st.button("✅ เพิ่มเพลงที่เลือกเข้า Playlist", type="primary", use_container_width=True):
        if selected_files:
            # ตรวจสอบว่ากรอกครบทุกช่องหรือไม่
            missing_info = []
            for idx, item in enumerate(selected_files):
                if not item['title'] or not item['artist']:
                    missing_info.append(item['file'].name)
            
            if missing_info:
                st.error(f"❌ กรุณากรอกชื่อเพลงและศิลปินให้ครบสำหรับ: {', '.join(missing_info)}")
            else:
                # เพิ่มเพลงทั้งหมดเข้า playlist
                for item in selected_files:
                    audio_data = item['file'].getvalue()
                    st.session_state.playlist.add_song(
                        item['title'],
                        item['artist'],
                        audio_data
                    )
                st.success(f"✅ เพิ่ม {len(selected_files)} เพลงเรียบร้อย!")
                st.rerun()
        else:
            st.warning("กรุณาเลือกไฟล์อย่างน้อย 1 ไฟล์")

st.markdown("---")
st.markdown("**หรือเพิ่มเพลงโดยไม่มีไฟล์:**")

col1, col2 = st.columns(2)
with col1:
    manual_title = st.text_input("ชื่อเพลง", key="manual_title")
with col2:
    manual_artist = st.text_input("ชื่อศิลปิน", key="manual_artist")

if st.button("เพิ่มเพลง (ไม่มีไฟล์เสียง)"):
    if manual_title and manual_artist:
        st.session_state.playlist.add_song(manual_title, manual_artist, None)
        st.rerun()
    else:
        st.error("กรุณากรอกชื่อเพลงและศิลปิน")

st.divider()

# --- 2. ส่วนแสดงรายการเพลง ---
st.subheader("📋 รายการเพลงของคุณ")
playlist_content = st.session_state.playlist.display_playlist()
if playlist_content:
    for song_str in playlist_content:
        st.write(song_str)
else:
    st.write("ยังไม่มีเพลงในรายการ")

st.write(f"📊 จำนวนเพลงทั้งหมด: {st.session_state.playlist.length}")

st.divider()

# --- 3. ส่วนควบคุมการเล่น ---
st.subheader("🎮 เครื่องเล่นเพลง")
if st.session_state.playlist.current_song:
    st.session_state.playlist.play_current_song()

col_ctrl1, col_ctrl2, col_ctrl3 = st.columns(3)
with col_ctrl1:
    if st.button("⏪ Previous", use_container_width=True):
        st.session_state.playlist.prev_song()
        st.rerun()
with col_ctrl2:
    if st.button("⏹️ Stop", use_container_width=True):
        st.info("หยุดเล่นชั่วคราว")
with col_ctrl3:
    if st.button("⏩ Next", use_container_width=True):
        st.session_state.playlist.next_song()
        st.rerun()

st.divider()

# --- 4. ส่วนการลบเพลง ---
st.subheader("🗑️ ลบเพลง")
del_title = st.text_input("ชื่อเพลงที่ต้องการลบ")
if st.button("ลบเพลง", type="secondary"):
    if del_title:
        st.session_state.playlist.delete_song(del_title)
        st.success(f"ลบเพลง '{del_title}' แล้ว")
        st.rerun()
    else:
        st.error("กรุณากรอกชื่อเพลง")
