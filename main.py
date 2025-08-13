import subprocess
import sys
import os
import json
from urllib.parse import urlparse, parse_qs

class RobustVideoDownloader:
    def __init__(self):
        self.ensure_yt_dlp()
    
    def ensure_yt_dlp(self):
        """Check if yt-dlp is available, install if not"""
        try:
            import yt_dlp
            print("✓ yt-dlp is available")
        except ImportError:
            print("Installing yt-dlp...")
            subprocess.check_call([sys.executable, "-m", "pip", "install", "yt-dlp"])
            import yt_dlp
    
    def validate_url(self, url):
        """Validate YouTube URL"""
        valid_domains = ['youtube.com', 'youtu.be', 'm.youtube.com', 'www.youtube.com']
        parsed = urlparse(url)
        return any(domain in parsed.netloc for domain in valid_domains)
    
    def get_video_info(self, url):
        """Get video information without downloading"""
        try:
            import yt_dlp
            
            ydl_opts = {
                'quiet': True,
                'no_warnings': True,
            }
            
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=False)
                return {
                    'title': info.get('title', 'Unknown'),
                    'duration': info.get('duration', 0),
                    'view_count': info.get('view_count', 0),
                    'uploader': info.get('uploader', 'Unknown'),
                    'formats': len(info.get('formats', []))
                }
        except Exception as e:
            return None
    
    def download_video(self, url, quality='best', output_path='.'):
        """Download video with multiple fallback options"""
        import yt_dlp
        
        # Multiple quality options as fallback
        quality_options = [
            'best[height<=1080]',
            'best[height<=720]', 
            'best[height<=480]',
            'worst'
        ]
        
        if quality == 'audio':
            quality_options = ['bestaudio', 'worst']
        
        for quality_format in quality_options:
            try:
                ydl_opts = {
                    'format': quality_format,
                    'outtmpl': os.path.join(output_path, '%(title)s.%(ext)s'),
                    'ignoreerrors': True,
                    'no_warnings': True,
                }
                
                with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                    print(f"Trying quality: {quality_format}")
                    ydl.download([url])
                    return True
                    
            except Exception as e:
                print(f"Failed with {quality_format}: {str(e)}")
                continue
        
        return False
    
    def run(self):
        """Main download interface"""
        print("=== Robust YouTube Downloader ===")
        
        while True:
            try:
                url = input("\nEnter YouTube URL (or 'quit' to exit): ").strip()
                
                if url.lower() == 'quit':
                    break
                
                if not self.validate_url(url):
                    print("❌ Invalid YouTube URL")
                    continue
                
                print("📊 Getting video information...")
                info = self.get_video_info(url)
                
                if not info:
                    print("❌ Could not fetch video information")
                    continue
                
                print(f"📹 Title: {info['title']}")
                print(f"👤 Uploader: {info['uploader']}")
                print(f"⏱️  Duration: {info['duration']} seconds")
                print(f"👀 Views: {info['view_count']:,}")
                print(f"🎬 Available formats: {info['formats']}")
                
                # Quality selection
                print("\nQuality options:")
                print("1. Best quality")
                print("2. Medium quality (720p)")
                print("3. Low quality (480p)")
                print("4. Audio only")
                
                choice = input("Select quality (1-4, default=1): ").strip() or "1"
                
                quality_map = {
                    "1": "best",
                    "2": "best[height<=720]", 
                    "3": "best[height<=480]",
                    "4": "audio"
                }
                
                selected_quality = quality_map.get(choice, "best")
                
                print("⬇️  Starting download...")
                success = self.download_video(url, selected_quality)
                
                if success:
                    print("✅ Download completed!")
                else:
                    print("❌ Download failed with all quality options")
                    
            except KeyboardInterrupt:
                print("\n👋 Download cancelled by user")
                break
            except Exception as e:
                print(f"❌ Unexpected error: {str(e)}")

if __name__ == "__main__":
    downloader = RobustVideoDownloader()
    downloader.run()
