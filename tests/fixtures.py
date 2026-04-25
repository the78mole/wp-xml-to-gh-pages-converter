"""Minimal WordPress WXR fixture used by the test suite."""

SAMPLE_WXR = """\
<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0"
     xmlns:content="http://purl.org/rss/1.0/modules/content/"
     xmlns:wfw="http://wellformedweb.org/CommentAPI/"
     xmlns:dc="http://purl.org/dc/elements/1.1/"
     xmlns:wp="http://wordpress.org/export/1.2/"
     xmlns:excerpt="http://wordpress.org/export/1.2/excerpt/">
  <channel>
    <title>Test Blog</title>
    <link>https://testblog.example.com</link>
    <description>A test WordPress blog</description>

    <!-- Home page -->
    <item>
      <title>Home</title>
      <wp:post_name>home</wp:post_name>
      <wp:post_type>page</wp:post_type>
      <wp:status>publish</wp:status>
      <wp:post_date>2024-01-01 00:00:00</wp:post_date>
      <dc:creator>admin</dc:creator>
      <content:encoded><![CDATA[<p>Welcome to our site!</p>]]></content:encoded>
      <excerpt:encoded><![CDATA[Welcome to our site!]]></excerpt:encoded>
    </item>

    <!-- About page -->
    <item>
      <title>About Us</title>
      <wp:post_name>about</wp:post_name>
      <wp:post_type>page</wp:post_type>
      <wp:status>publish</wp:status>
      <wp:post_date>2024-01-02 00:00:00</wp:post_date>
      <dc:creator>admin</dc:creator>
      <content:encoded><![CDATA[<h2>Our Story</h2><p>We are a small team.</p>]]></content:encoded>
      <excerpt:encoded><![CDATA[]]></excerpt:encoded>
    </item>

    <!-- Impressum page -->
    <item>
      <title>Impressum</title>
      <wp:post_name>impressum</wp:post_name>
      <wp:post_type>page</wp:post_type>
      <wp:status>publish</wp:status>
      <wp:post_date>2024-01-03 00:00:00</wp:post_date>
      <dc:creator>admin</dc:creator>
      <content:encoded><![CDATA[<p>Impressum content here.</p>]]></content:encoded>
      <excerpt:encoded><![CDATA[]]></excerpt:encoded>
    </item>

    <!-- Draft page – should be ignored -->
    <item>
      <title>Draft Page</title>
      <wp:post_name>draft-page</wp:post_name>
      <wp:post_type>page</wp:post_type>
      <wp:status>draft</wp:status>
      <wp:post_date>2024-01-04 00:00:00</wp:post_date>
      <dc:creator>admin</dc:creator>
      <content:encoded><![CDATA[<p>Not published.</p>]]></content:encoded>
      <excerpt:encoded><![CDATA[]]></excerpt:encoded>
    </item>

    <!-- Attachment – should be extracted as media -->
    <item>
      <title>Some image</title>
      <wp:post_name>some-image</wp:post_name>
      <wp:post_type>attachment</wp:post_type>
      <wp:status>inherit</wp:status>
      <wp:post_date>2024-01-05 00:00:00</wp:post_date>
      <dc:creator>admin</dc:creator>
      <wp:attachment_url>https://testblog.example.com/wp-content/uploads/2024/01/some-image.jpg</wp:attachment_url>
      <content:encoded><![CDATA[A beautiful photo]]></content:encoded>
      <excerpt:encoded><![CDATA[]]></excerpt:encoded>
    </item>

    <!-- Blog post -->
    <item>
      <title>My First Post</title>
      <wp:post_name>my-first-post</wp:post_name>
      <wp:post_type>post</wp:post_type>
      <wp:status>publish</wp:status>
      <wp:post_date>2024-02-14 10:00:00</wp:post_date>
      <dc:creator>jdoe</dc:creator>
      <content:encoded><![CDATA[<!-- wp:paragraph --><p>Hello world!</p><!-- /wp:paragraph -->]]></content:encoded>
      <excerpt:encoded><![CDATA[<p>A short excerpt.</p>]]></excerpt:encoded>
      <category domain="category" nicename="news"><![CDATA[News]]></category>
      <category domain="post_tag" nicename="hello"><![CDATA[hello]]></category>
    </item>

    <!-- Second blog post -->
    <item>
      <title>Second Post</title>
      <wp:post_name>second-post</wp:post_name>
      <wp:post_type>post</wp:post_type>
      <wp:status>publish</wp:status>
      <wp:post_date>2024-03-01 08:00:00</wp:post_date>
      <dc:creator>jdoe</dc:creator>
      <content:encoded><![CDATA[<p>Second article content.</p><img src="https://testblog.example.com/wp-content/uploads/2024/01/some-image.jpg" alt="Some image" />]]></content:encoded>
      <excerpt:encoded><![CDATA[]]></excerpt:encoded>
    </item>
  </channel>
</rss>
"""
