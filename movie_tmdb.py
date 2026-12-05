# -*- coding: utf-8 -*-
# #!/usr/bin/python
import urllib.request, urllib.parse, urllib.error
import json, os, io, sys, pickle, time
import requests
from datetime import datetime
from common import genLog, openActorDB, openMezzmoDB
from actor_tmdb import getImage, actorFile
from tvshow_tmdb import selectTVshow, selectMezzmoTVShow, filenameFix, getNFOfolder
from mezzmo_maint import mezzmomaintmenu, backupresponse, checkMezzmo

base_url = 'https://api.themoviedb.org/3/search/movie?'
movie_url = 'https://api.themoviedb.org/3/movie/{}?'
poster_base = 'https://image.tmdb.org/t/p/w500'
backdrop_base = 'https://image.tmdb.org/t/p/original'
version_name = 'version v1.0.26'
version  = "1.0.26"
headers = {'User-Agent': 'Mezzmo Artwork Checker ' + version}
tmdb_key = ''
imgsize = "w300"
file = ''

def nfoMenu(ac_config, option):                     # NFO Main Menu

    try:
        global tmdb_key
        tmdb_key = ac_config['tmdb_key']
        imgsize = ac_config['imgsize']
        tmdb_lang = ac_config['language']
        movie = rel_year = ''
        nfolocation = ac_config['nfolocation']
        subfold = ac_config['subfold']
        #mezzmoposterpath = ac_config['mezzmoposterpath']
        #mezzmopath = ac_config['mezzmopath']
        mezzconn = ac_config['mezzconn']
        #mezzfull = ac_config['mezzfull']
        #uplocation = ac_config['uplocation']

        state_save = {
                     'mezzmo_reminder': '',
                     'backup_reminder': ''
                     }

        with open("state_save.pkl", "wb") as f:
            pickle.dump(state_save, f)
        f.close()

        choice = '-1'
        while choice.lower() not in ['0', 'x']:
            os.system('cls')
            print('\t\tMezzmo Metadata Utility\n')
            print(' 1.  Creates Movie NFO file based upon title')
            print(' 2.  Creates TV Show series.xml file based upon title')
            print(' 3.  Creates TV Show Episode NFO files based upon title')      
            print(' 4.  Directly Update Movie metadata in Mezzmo')
            print(' 5.  Directly Update Episode(s) metadata in Mezzmo')
            print(' 6.  Future  ')
            print(' 7.  Future  ')
            print(' 8.  Future  ')
            print(' 9.  Future  ')
            print('10.  Mezzmo Database Maintenance Utilities\n\n')
            choice = input(' Enter Metadata command (or X to Exit) ? ')

            if choice == '1':                              
                movie = input(' Enter movie title  (i.e. Star Wars) ?\n')
                rel_year = input(' Enter movie year or hit enter to leave blank (i.e. 1977) ?\n')
                print('\n')
                mgenlog = 'NFO movie search on: ' + movie + ' ' + rel_year
                genLog(mgenlog)
                movielist = getMovieList(tmdb_key, movie, rel_year)
                if len(movielist) == 0:
                    mgenlog = 'No matching movies found'
                    print('\n No matching movies found')
                    #genLog(mgenlog, 'Yes')
                    sys.exit()
                else:
                    movieselection = getMovieSelection(movielist, 'nfo')
                if movieselection == 0:
                    print('\n No movie selected')
                else:
                    moviedetails = getMovieDetails(tmdb_key, movieselection)
                if moviedetails == 0:
                    print(' No movie details received.')
                else:
                    parseMovieDetails(moviedetails, nfolocation, subfold)
            elif choice == '2':
                selectTVshow(tmdb_key, imgsize, tmdb_lang, nfolocation, subfold)
            elif choice == '3':
                selectMezzmoTVShow(ac_config, 'nfo', int(choice))                  
            elif choice == '4':
                movielist, movieID = selectMezzmoMovie(ac_config, 'meta', int(choice), 1)
                
                if len(movielist) == 0:
                    mgenlog = 'No matching movies found'
                    print('\n')
                    genLog(mgenlog, 'Yes')
                    movieselection = 0
                else:
                    movieselection = getMovieSelection(movielist, 'mezzmo')

                if movieselection == 0:
                    print('\n No movie selected')
                else:
                    moviedetails = getMovieDetails(tmdb_key, movieselection)

                    if moviedetails != 0:
                        #print(movieID + ' ' + str(moviedetails))
                        movie_dict = parseMovieDetails(moviedetails, nfolocation, subfold, 1)
                        mezzrunning = checkMezzmo(ac_config)     
                        while mezzrunning == 0:
                            os.system('cls')
                            print('Mezzmo running detected.  You will need to shutdown Mezzmo to continue.')
                            choicem = input('\nHave you shtudown Mezzmo (Y/N) or Enter X to Exit:  ')
                            if choicem.lower() == 'x':
                                return
                            mezzrunning = checkMezzmo(ac_config)      
                        backupresponse(ac_config)                                           # Prompt and perform backup if Mezzmo not running
                        print("\n")
                        mgenlog = 'Beginning Mezzmo metadata direct database updates.'
                        genLog(mgenlog, 'yes')
                        time.sleep(1.0)     
                        updateMezzmoMovie(movieID, movie_dict, mezzconn)                    # Begin updating Mezzmo DB
                        #input('Hit enter to continue')

            elif choice == '5':
                selectMezzmoTVShow(ac_config, 'meta', int(choice), 1)
            elif choice == '10':
                mezzmomaintmenu(ac_config)
            elif choice.lower() == 'x':
                mgenlog = 'User chose to exit out of metadata functions.'
                genLog(mgenlog)
                return

    except Exception as e:
        print (e)
        print(' There was an error getting the NFO menu')


def selectMezzmoMovie(ac_config, option, nfochoice,  direct = 0):    # Searches Mezzmo database for a list of matching Movie Titles

        global tmdb_lang, uplocation, tmdb_key
        key = ac_config['tmdb_key']
        imgsize = ac_config['imgsize']
        mezzmoposterpath = ac_config['mezzmoposterpath']
        mezzmopath = ac_config['mezzmopath']
        mezzconn = ac_config['mezzconn']
        mezzfull = ac_config['mezzfull']
        tmdb_lang = ac_config['language']
        uplocation = ac_config['uplocation']
        nfolocation = ac_config['nfolocation']
        subfold = ac_config['subfold']

        tmdb_key = key                                         # Set global value of TMDb key

        movielist = []
        movieID = 0
        movietitle =  ''
        movietitle = input('\n Enter Movie title  (i.e. Close Encounters) ?\n')
        if len(movietitle) < 2:
            return
        if option == 'nfo':  
            mgenlog = 'User selected to create NFO file(s) for movie: ' + movietitle
            genLog(mgenlog)
        else:
            mgenlog = 'User selected to update Mezzmo movie metadata for: ' + movietitle
            genLog(mgenlog)

        db = openMezzmoDB(mezzconn)
        #genLog('Mezzfull: ' + mezzfull + ' ' + str(len(mezzfull)))
        if movietitle.endswith('-'):
            target = movietitle.rstrip('-') + "%"
        else:
            target = "%" + movietitle + "%"

        dbcurr = db.execute('SELECT ID, Title from MGOFile where Title like ? and    \
        track = 0 LIMIT 20', (target,))

        dbtuples = dbcurr.fetchall()
        del dbcurr
        
        mgenlog = 'The number of movie matches: ' + str(len(dbtuples))
        genLog(mgenlog) 
        
        #if str(len(dbtuples)):
        #    print(str(dbtuples))
        db.close()
        if len(dbtuples) > 1:
            # print(str(dbtuples))
            os.system('cls')
            if option == 'nfo':             
                print("\t\tSelect Movie to Create NFO files\n\n")
            else:
                print("\t\tSelect Movie to Update Mezzmo metadata\n\n")
            for x in range(len(dbtuples)):
                print(str(x+1) + "\t" + dbtuples[x][1])
            choice = input('\n Enter number of the Movie or 0 to exit ? ')          
            if choice == "0":
                #db.close()
                return movielist, movieID 
            else:
                movie = dbtuples[int(choice) - 1][1]
                movieID = str(dbtuples[int(choice) - 1][0])
        elif len(dbtuples) == 1:
            movie = dbtuples[0][1]
            movieID =  str(dbtuples[0][0])
            print('\n')
            mgenlog = 'Exact movie found in Mezzmo: ' + dbtuples[0][1]
            genLog(mgenlog, 'Yes')
        else:
            mgenlog = 'There were no matching movie titles found in the Mezzmo database.'
            genLog(mgenlog, 'Yes')
            print('Please ensure that Mezzmo has discovered the associated media files and confirm the movie name.')
            #db.close()
            input('Hit Enter to continue')
            return movielist, movieID 
        mgenlog = 'Mezzmo Movie selected: ' + movieID + ' - ' + movie
        genLog(mgenlog)
        #print(tvshow + "  " + seriesID)

        movielist = getMovieList(key, movie, '')       
        if len(movielist) == 0:
            retry_movie = ''
            while retry_movie != 'x' and len(movielist) == 0:
                retry_movie = input('No movie found on TMDB with this title.  Enter new title to search or X to return:  \n')
                movielist = getMovieList(key, retry_movie, '')  
            if retry_movie.lower() == 'x'	:
                return movielist, movieID 
        #print(str(movielist))
        #input('Hit enter to continue')
        if direct == 0:
            return movielist
        else:                                                        # Return movie ID for direct Mezzmo updates
            return movielist, movieID 


def getMovieList(tmdb_key, movie, rel_year):

    try:
        movielist = []
        hencoded = urllib.parse.urlencode(headers)

        parms = {'api_key': tmdb_key,                      #  TMDB URL Parms
                'language': 'en-US',
                'accept': 'application/json',
                'adult': False,
                'primary_release_year': rel_year,                      
                'query': movie,
                }  

        queryInfo = urllib.parse.urlencode(parms)
        reqnew = urllib.parse.quote(base_url, safe=':/?')
        request = reqnew + queryInfo

        #print(request)

        jresponse = requests.get(request, headers=headers)
        if int(jresponse.status_code) != 200:
            mgenlog = 'An error response code ' + str(jresponse.status_code) + ' was received from TMDB.'
            genLog(mgenlog, 'Yes')
            return movielist

        jdata = jresponse.json()

        #print(str(jdata))

        counter = 0
        while counter < len(jdata['results']) and counter < 10:
            currmovie = {} 
            currmovie['order'] = counter + 1    
            currmovie['title'] = (jdata['results'][counter]['title'])
            currmovie['year'] = (jdata['results'][counter]['release_date'][:4])
            currmovie['tmdb_id'] = (jdata['results'][counter]['id'])
            currmovie['overview'] = (jdata['results'][counter]['overview'])
            counter += 1
            #print(year[:4] + '\t' + title)
            movielist.append(currmovie)
            #print(str(counter))
            #print(str(currmovie))
            del currmovie
        #print(str(movielist))
        return movielist

    except Exception as e:
        print (e)
        print(' There was an error getting the movie ID')
        return movielist 


def getMovieSelection(movielist, type = ''):              # Get Movie selection   

    try:
        global file
        os.system('cls')
        
        print('\n    Year\t\tTitle\t\t\t\t\t\tOverview\n')
        for x in range(len(movielist)):
            if len(movielist[x]['year']) < 4:
                year = '    '
            else:
                year = movielist[x]['year']
            if x < 9:
                #print(' ' + str(movielist[x]['order']) + '.  ' + year + '    '    \
                #+ movielist[x]['title'])
                print(' ' + str(movielist[x]['order']) + '.  ' + year + '    '    \
                + "{:<48}".format(movielist[x]['title'][:44]) + movielist[x]['overview'][:70])

            else:
                print(' ' + str(movielist[x]['order']) + '. ' + year + '    '    \
                + movielist[x]['title']) 

        choice = -2
        while choice != -1 or choice > len(movielist) - 1:
            choice = input('\n Enter number of movie to get details or 0 to exit ?  ')
            if len(choice) > 0 and str(choice).isdigit() and int(choice) != 0:     # Vaild entry
                choice = int(choice) - 1
            elif len(choice) == 0 or str(choice).isdigit() and int(choice) == 0:   # User exit
                mgenlog = 'User requested to exit.'
                genLog(mgenlog, 'Yes')
                return
            if not str(choice).isdigit() or choice > len(movielist) - 1:           # Invalid entry
                print(' Invalid entry.  Please select a movie number')
                choice = -2
            elif choice > -1 and choice < len(movielist):                          # Valid entry
                mgenlog = 'User selected ' + str(choice + 1) + ' - ' + movielist[choice]['title']
                genLog(mgenlog)
                break
        
        if type == 'nfo':                                              # Option to use a diferent NFO movie title
            print ('\n Hit enter to use movie title as the NFO name or enter a new file ')
            choice2 = input(' name to use.  (i.e. Road House 2024)  ?\n')
            if len(choice2) > 0:
                file = choice2
                mgenlog = 'User entered custom NFO file name: ' + choice2
                genLog(mgenlog)
        return movielist[choice]          

    except Exception as e:
        print (e)
        mgenlog = ' There was an error getting the movie selection'
        genLog(mgenlog, 'Yes')
        return 0 


def getMovieDetails(tmdb_key, movieselection):                    # Get Movie details   

    try:
        os.system('cls')
        #print(str(movieselection))

        tmdb_id = movieselection['tmdb_id']
        details_url = movie_url.format(tmdb_id)

        hencoded = urllib.parse.urlencode(headers)

        parms = {'api_key': tmdb_key,                             #  TMDB URL Parms
                'language': 'en-US',
                'accept': 'application/json',
                'adult': False,                    
                'append_to_response': 'casts,trailers,releases',
                }  

        queryInfo = urllib.parse.urlencode(parms)
        reqnew = urllib.parse.quote(details_url, safe=':/?')
        request = reqnew + queryInfo

        #print(request)

        jresponse = requests.get(request, headers=headers)
        mdata = jresponse.json()

        #print(str(mdata))
        return(mdata)


    except Exception as e:
        print (e)
        mgenlog = 'There was an error getting the movie details'
        genLog(mgenlog, 'Yes')
        return 0


def parseMovieDetails(mdata, nfolocation, subfold, direct = 0):     # Parse JSON movie details data

    try:
        global file
        movie_dict = {}
        if 'title' in mdata.keys():
            if len(file) > 0:                                       # Use file name from user
                title = file
            else:
                title = mdata['title']
            #print(title)
        if title != None:
            title_split = title.split(' ' , 1)
            #print(title_split)
            if title_split[0].lower() in ['a', 'an', 'the']: 
               sort_title = title_split[1] + ', ' + title_split[0]
            else:
                sort_title = title
        if 'id' in mdata.keys():
            id = str(mdata['id'])
        else:
            id = None
            #print(mdata['id'])
        if 'imdb_id' in mdata.keys():
            imdb_id = mdata['imdb_id']
        else:
            imdb_id = None
            #print(mdata['imdb_id'])
        if 'tagline' in mdata.keys() and len(mdata['tagline']) > 0:
            tagline = mdata['tagline']
            #print(mdata['tagline'])
        else:
            tagline = None   
        if 'homepage' in mdata.keys() and len(mdata['homepage']) > 0:
            homepage = mdata['homepage']
            #print(mdata['homepage'])
        else:
            homepage = None
        if 'release_date' in mdata.keys():
            release_date = mdata['release_date']
            release_year = mdata['release_date'][:4]
            #print(mdata['release_date'])
            #print(mdata['release_date'][:4])
        else:
            release_date = None
            release_year = None
        if 'vote_average' in mdata.keys():
            vote_average = mdata['vote_average']
            #print(str(mdata['vote_average']))
        else:
            vote_average = None
        if 'belongs_to_collection' in mdata.keys() and mdata['belongs_to_collection'] != None:
            collection = mdata['belongs_to_collection']['name']
            #print(str(mdata['belongs_to_collection']['name']))
        else:
            collection = None
        if 'overview' in mdata.keys() and len(mdata['overview']) > 0:
            overview = mdata['overview']
            #print(str(mdata['overview']))
        else:
            overview = None
        if 'genres' in mdata.keys():
            genres = mdata.get('genres')
            genrelist = []
            for genre in range(len(genres)):
                genrelist.append(genres[genre]['name']) 
            #print(str(genrelist))
        else:
            genrelist = None          
        if 'releases' in mdata.keys():
            mpaa = 'NR'
            releases = mdata.get('releases')
            countries = releases.get('countries')
            for country in range(len(countries)):
                if 'iso_3166_1' in countries[country].keys():
                    if countries[country]['iso_3166_1'] == 'US':
                        mpaa = countries[country]['certification']
                        #print(mpaa)
                        break
        else:
            mpaa = None  
        if 'production_companies' in mdata.keys():
            production_companies = mdata.get('production_companies')
            studiolist = []
            for company in range(len(production_companies)):
                studiolist.append(production_companies[company]['name'])
            #print(str(studiolist))
        else:
            studiolist = None                             
        if 'casts' in mdata.keys():
            cast = mdata.get('casts')
            actors = cast.get('cast')
            actorlist = []
            #actcount = 0
            for actor in range(len(actors)):
                if actors[actor]['known_for_department'] == 'Acting':
                    actorlist.append(actors[actor]['name'])
                    #actorder = actors[actor]['order']
                    #actcount +=1
            #print(str(actorlist))
        else:
            actorlist = None
        if 'casts' in mdata.keys():
            crew = mdata.get('casts')
            crews = crew.get('crew')
            producerlist = []
            directorlist = []
            writerlist = []
            for crew in range(len(crews)):
                name = crews[crew]['name']
                department = crews[crew]['department']
                job = crews[crew]['job']
                if department.lower() in ['writing'] and job.lower() in       \
                ['writer', 'screenplay', 'short story']:
                    writerlist.append(name)
                elif department.lower() in ['production'] and job.lower() in       \
                ['producer', 'executive producer', 'co-producer']:
                    producerlist.append(name)
                elif department.lower() in ['directing'] and job.lower() in       \
                ['director']:
                    directorlist.append(name)
            #print('Writer list: ' + str(writerlist))  
            #print('Producer list: ' + str(producerlist))
            #print('Director list: ' + str(directorlist))
        else:
            writerlist = None
            producerlist = None
            directorlist = None               

        if 'trailers' in mdata.keys():
            videos = mdata.get('trailers')
            trailers = videos.get('youtube')
            trailerlist = []
            for trailer in trailers:
                if trailer['type'] == 'Trailer':
                    trailerlist.append('https://www.youtube.com/watch?v=' + trailer['source'])
                    #print('https://www.youtube.com/watch?v=' + trailer['source'])
        else:
            trailerlist = None

        movie_dict['title'] = title
        movie_dict['sorttitle'] = sort_title
        movie_dict['plot'] = overview
        movie_dict['overview'] = overview
        movie_dict['tagline'] = tagline
        movie_dict['collection'] = collection      
        movie_dict['tmdb_id'] = id
        movie_dict['imdb_id'] = imdb_id
        movie_dict['rating'] = vote_average   
        movie_dict['premiered'] = release_date
        movie_dict['release_year'] = release_year
        movie_dict['mpaa'] = mpaa
        movie_dict['website'] = homepage   
        movie_dict['genrelist'] = genrelist
        movie_dict['studiolist'] = studiolist
        movie_dict['writerlist'] = writerlist
        movie_dict['producerlist'] = producerlist
        movie_dict['directorlist'] = directorlist
        movie_dict['actorlist'] = actorlist
        movie_dict['trailerlist'] = trailerlist

        #print(movie_dict)
        #input('Hit enter to continue')

        if direct == 1:
            return movie_dict
        
        title = filenameFix(title)                                    # Eliminate invalid file name characters
        nfofolder = getNFOfolder(nfolocation, subfold, title)           # Calculate NFO folder location  
        createNfoFile(title, id, imdb_id, tagline, homepage, release_date, mpaa, collection, overview, \
        genrelist, studiolist, writerlist, producerlist, directorlist, actorlist, trailerlist, nfofolder)
        getArtwork(title, mdata, nfofolder)
        createExtrasFile(title, id, vote_average, homepage, producerlist, actorlist, trailerlist, nfofolder)
        choice3 = input('\n Would you like to check for new actor / actress artwork (Y/N) ?\n')
        if choice3.lower() =='y':
            print('\n')
            mgenlog = 'User chose to check for new actor artwork'
            genLog(mgenlog)
            checkActorImages(actorlist)
        mgenlog = ' Mezzmo Artwork Checker NFO creation process completed.'
        genLog(mgenlog, 'Yes')       

    except Exception as e:
        print (e)
        genLog(e)
        print(' There was an error parsing the movie details')
        return 0

def updateMezzmoMovie(file_id, movie_dict, mezzconn):    # Update Mezzmo Movie data

    try:
        db = openMezzmoDB(mezzconn)
        title = movie_dict.get('title', '')
        sorttitle = movie_dict.get('sorttitle', '')
        plot = movie_dict.get('plot', '')
        overview = movie_dict.get('overview', '')
        tagline = movie_dict.get('tagline', '')
        collection = movie_dict.get('collection', None)
        tmdb_id = str(movie_dict.get('tmdb_id', ''))
        imdb_id = str(movie_dict.get('imdb_id', ''))
        rating = int(movie_dict.get('rating', '0'))
        premiered = movie_dict.get('premiered', '')
        release_year = movie_dict.get('release_year', '')
        mpaa = movie_dict.get('mpaa', '')
        website = movie_dict.get('website', '')
        genrelist = movie_dict.get('genrelist', None)
        studiolist = movie_dict.get('studiolist', None)
        writerlist = movie_dict.get('writerlist', None)
        producerlist = movie_dict.get('producerlist', None)
        directorlist = movie_dict.get('directorlist', None)
        actorlist = movie_dict.get('actorlist', None)
        trailerlist = movie_dict.get('trailerlist', None)

        #print(actorlist)

        lkcurr = db.execute('SELECT Lock from MGOFile WHERE ID = ?', (file_id,))      # Check for media file lock
        lktuple = lkcurr.fetchone()
        if not lktuple or lktuple[0] == 1:
            mgenlog = 'Unable to update Mezzmo MGOFile table due to lock on media file: ' + title
            genLog(mgenlog, 'yes')
            lockinput = input('Do you want to contineu with the Mezzmo metadata updates (Y/N) ? ')
            if 'y' in lockinput.lower():
                mgenlog = 'Continuing Mezzmo metadata updates'
                genLog(mgenlog)
            else:
                mgenlog = 'User chose to not override the Mezzmo media lock.'
                genLog(mgenlog)
                db.close()
                return
        else:
            mgenlog = 'Mezzmo update beginning: ' + title
            genLog(mgenlog, 'yes')

        try:                                               # Convert date time values for Mezzmo DB format
            past_datetime = datetime.strptime("1899-12-30", "%Y-%m-%d")
            new_datetime = datetime.strptime(premiered, "%Y-%m-%d")
            days_since = float((new_datetime - past_datetime).days)
            month = new_datetime.month
            year = new_datetime.year
        except:
            days_since = 0.0
            month = 0
            year = 0
            mgenlog = 'An error occurred converting the premiered date'
            genLog(mgenlog) 

        #print(title + '  ' + plot + '  ' + mpaa + '  ' + premiered + '  ' + tmdb_id + '  ' + website +  sorttitle)
        #print('Release date and month: ' + str(days_since) + ' ' + str(month))

        dccurr = db.execute('SELECT ID FROM MGOFileContentRating WHERE           \
        ContentRating=?', (mpaa,))
        dctuple = dccurr.fetchone()
        del dccurr

        if dctuple:                                        # Lookup Content Rating / Index in Mezzmo
            crating = dctuple[0]
        else:
            crating = 0
        
        if collection != None:
            dscurr = db.execute('SELECT ID FROM MGOFileAlbum WHERE Data=?', (collection,))       # Does series already Movie Collection in Mezzmo
            dstuple = dscurr.fetchone()
            del dscurr
            #print('TV Show: ' + newseries)
            if dstuple:                                                                          # If exists update Movie Collection series
                db.execute('DELETE FROM MGOFileAlbumRelationship WHERE FileID=?', (file_id,))    # Delete existing series relationship
                db.execute('INSERT into MGOFileAlbumRelationship (FileID, ID)     \
                values (?, ?)', (file_id, dstuple[0],))
            else:
                db.execute('INSERT into MGOFileAlbum (Data) values (?)', (collection,))          # If not add new Movie Collection to Mezmo
                mgenlog = 'Mezzmo Movie Collection not found and added to MGOFileAlbum: ' + collection
                genLog(mgenlog, 'yes')
                dscurr = db.execute('SELECT ID FROM MGOFileAlbum WHERE Data=?', (collection,))   # Get Movie Collection ID from Mezzmo
                dstuple = dscurr.fetchone()
                del dscurr                                                                       # Update movie with new series ID
                db.execute('INSERT into MGOFileAlbumRelationship (FileID, ID)     \
                values (?, ?)', (file_id, dstuple[0],))
            mgenlog = 'Movie Collection name updated for: ' + collection
            genLog(mgenlog, 'Yes')

        db.execute('UPDATE MGOfile set Title=?, Description=?, Ranking=?, Month=?,     \
        ReleaseDate=?, Year=?, TheMovieDb_ID=?, URL=?, SortTitle=?, ContentRatingID=?, \
        IMDB_ID=?                                                                      \
        WHERE ID=?', (title, plot, rating, month, days_since, year, tmdb_id, website,  \
        sorttitle, crating, imdb_id, file_id,))
        db.execute('DELETE FROM MGOAlbumArtistRelationship WHERE FileID=?', (file_id,))
        mgenlog = 'Mezzmo metadata MGOfile updates complete.'
        genLog(mgenlog, 'yes')

        if genrelist != None and len(genrelist) > 0:       # Genre table updates
            db.execute('DELETE FROM MGOFileGenreRelationship WHERE FileID=?', (file_id,))
            for genre in genrelist:
                #print('Checking genre: ' + genre)
                dccurr = db.execute('SELECT ID FROM MGOFileGenre WHERE Data=?', (genre,))
                dctuple = dccurr.fetchone()
                del dccurr
                if dctuple:
                    db.execute('INSERT into MGOFileGenreRelationship (FileID, ID)     \
                    values (?, ?)', (file_id, dctuple[0],))
                else:
                    mgenlog = 'Mezzmo genre not found in MGOFileGenre: ' + genre
                    genLog(mgenlog, 'yes')
            mgenlog = 'Mezzmo metadata genre updates complete.'
            genLog(mgenlog, 'yes')
        else:
            mgenlog = 'TMDB genrelist empty.  No Mezzmo genre updates to process.'
            genLog(mgenlog, 'yes')

        if actorlist != None and len(actorlist) > 0:       # Actor tables updates
            #print(actorlist)
            db.execute('DELETE FROM MGOFileArtistRelationship WHERE FileID=?', (file_id,))
            for actor in actorlist:
                #actor = actors[0]                          # Parse name from list of lists
                #print('Checking actor: ' + actor)
                dacurr = db.execute('SELECT ID FROM MGOFileArtist WHERE Data=?', (actor,))
                datuple = dacurr.fetchone()
                del dacurr
                if datuple:
                    db.execute('INSERT into MGOFileArtistRelationship (FileID, ID)     \
                    values (?, ?)', (file_id, datuple[0],))
                else:
                    db.execute('INSERT into MGOFileArtist (Data) values (?)', (actor,))
                    mgenlog = 'Mezzmo actor not found and added to in MGOFileArtist: ' + actor
                    genLog(mgenlog, 'yes')
                    dacurr = db.execute('SELECT ID FROM MGOFileArtist WHERE Data=?', (actor,))
                    datuple = dacurr.fetchone()
                    del dacurr                                      
                    db.execute('INSERT into MGOFileArtistRelationship (FileID, ID)     \
                    values (?, ?)', (file_id, datuple[0],))
            mgenlog = 'Mezzmo metadata actor updates complete.'
            genLog(mgenlog, 'yes')
        else:
            mgenlog = 'TMDB actorlist empty.  No Mezzmo actor updates to process.'
            genLog(mgenlog, 'yes')

        if studiolist != None and len(studiolist) > 0:       # Studio tables updates
            db.execute('DELETE FROM MGOFileProductionCompanyRelationship WHERE FileID=?', (file_id,))
            for studio in studiolist:
                #print('Checking studio: ' + studio)
                dscurr = db.execute('SELECT ID FROM MGOFileProductionCompany WHERE Data=?', (studio,))
                dstuple = dscurr.fetchone()
                del dscurr
                if dstuple:
                    db.execute('INSERT into MGOFileProductionCompanyRelationship (FileID, ID)     \
                    values (?, ?)', (file_id, dstuple[0],))
                else:
                    db.execute('INSERT into MGOFileProductionCompany (Data) values (?)', (studio,))
                    mgenlog = 'Mezzmo studio not found and added to in MGOFileProductionCompany: ' + studio
                    genLog(mgenlog, 'yes')
                    dscurr = db.execute('SELECT ID FROM MGOFileProductionCompany WHERE Data=?', (studio,))
                    dstuple = dscurr.fetchone()
                    del dscurr                                      
                    db.execute('INSERT into MGOFileProductionCompanyRelationship (FileID, ID)     \
                    values (?, ?)', (file_id, dstuple[0],))
            mgenlog = 'Mezzmo metadata studio updates complete.'
            genLog(mgenlog, 'yes')
        else:
            mgenlog = 'TMDB studiolist empty.  No Mezzmo studio updates to process.'
            genLog(mgenlog, 'yes')   
  
        if writerlist != None and len(writerlist) > 0:       # Writer tables updates
            db.execute('DELETE FROM MGOFileWriterRelationship WHERE FileID=?', (file_id,))
            for writer in writerlist:
                #print('Checking writer: ' + writer)
                dwcurr = db.execute('SELECT ID FROM MGOFileWriter WHERE Data=?', (writer,))
                dwtuple = dwcurr.fetchone()
                del dwcurr
                if dwtuple:
                    db.execute('INSERT into MGOFileWriterRelationship (FileID, ID)     \
                    values (?, ?)', (file_id, dwtuple[0],))
                else:
                    db.execute('INSERT into MGOFileWriter (Data) values (?)', (writer,))
                    mgenlog = 'Mezzmo writer not found and added to in MGOFileWriter: ' + writer
                    genLog(mgenlog, 'yes')
                    dwcurr = db.execute('SELECT ID FROM MGOFileWriter WHERE Data=?', (writer,))
                    dwtuple = dwcurr.fetchone()
                    del dwcurr                                      
                    db.execute('INSERT into MGOFileWriterRelationship (FileID, ID)     \
                    values (?, ?)', (file_id, dwtuple[0],))
            mgenlog = 'Mezzmo metadata writer updates complete.'
            genLog(mgenlog, 'yes')
        else:
            mgenlog = 'TMDB writerlist empty.  No Mezzmo writer updates to process.'
            genLog(mgenlog, 'yes')           

        if directorlist != None and len(directorlist) > 0:       # Director tables updates
            db.execute('DELETE FROM MGOFileCreatorRelationship WHERE FileID=?', (file_id,))
            for director in directorlist:
                #print('Checking director: ' + director)
                ddcurr = db.execute('SELECT ID FROM MGOFileCreator WHERE Data=?', (director,))
                ddtuple = ddcurr.fetchone()
                del ddcurr
                if ddtuple:
                    db.execute('INSERT into MGOFileCreatorRelationship (FileID, ID)     \
                    values (?, ?)', (file_id, ddtuple[0],))
                else:
                    db.execute('INSERT into MGOFileCreator (Data) values (?)', (director,))
                    mgenlog = 'Mezzmo director not found and added to in MGOFileCreator: ' + director
                    genLog(mgenlog, 'yes')
                    ddcurr = db.execute('SELECT ID FROM MGOFileCreator WHERE Data=?', (director,))
                    ddtuple = ddcurr.fetchone()
                    del ddcurr                                      
                    db.execute('INSERT into MGOFileCreatorRelationship (FileID, ID)     \
                    values (?, ?)', (file_id, ddtuple[0],))
            mgenlog = 'Mezzmo metadata director updates complete.'
            genLog(mgenlog, 'yes')
        else:
            mgenlog = 'TMDB directorlist empty.  No Mezzmo director updates to process.'
            genLog(mgenlog, 'yes')           

        if producerlist != None and len(producerlist) > 0:       # Producer tables updates
            db.execute('DELETE FROM MGOFileProducerRelationship WHERE FileID=?', (file_id,))
            for producer in producerlist:
                #print('Checking producer: ' + producer)
                dpcurr = db.execute('SELECT ID FROM MGOFileProducer WHERE Data=?', (producer,))
                dptuple = dpcurr.fetchone()
                del dpcurr
                if dptuple:
                    db.execute('INSERT into MGOFileProducerRelationship (FileID, ID)     \
                    values (?, ?)', (file_id, dptuple[0],))
                else:
                    db.execute('INSERT into MGOFileProducer (Data) values (?)', (producer,))
                    mgenlog = 'Mezzmo producer not found and added to in MGOFileProducer: ' + producer
                    genLog(mgenlog, 'yes')
                    dpcurr = db.execute('SELECT ID FROM MGOFileProducer WHERE Data=?', (producer,))
                    dptuple = dpcurr.fetchone()
                    del dpcurr                                      
                    db.execute('INSERT into MGOFileProducerRelationship (FileID, ID)     \
                    values (?, ?)', (file_id, dptuple[0],))
            mgenlog = 'Mezzmo metadata producer updates complete.'
            genLog(mgenlog, 'yes')
        else:
            mgenlog = 'TMDB producerlist empty.  No Mezzmo producer updates to process.'
            genLog(mgenlog, 'yes')   

        db.commit()
        db.close()
        time.sleep(0.1)

        mgenlog = 'Mezzmo metadata successfully updated.'
        genLog(mgenlog, 'yes')

        addtrailers = input('Do you want to update the movie trailer information (Y/N) ? ')
        if addtrailers.lower() == 'y':

            db = openMezzmoDB(mezzconn)
            db.execute('DELETE from MGOFIleExtras WHERE FileID=?', (file_id,))
            count = 1
            for trailer in trailerlist:
                db.execute('INSERT into MGOFIleExtras (ID, FileID, TypeUID, File) values  \
                (?, ?, ?, ?)', (count, file_id, 8388612, trailer,))
                count += 1
            db.commit()
            db.close()
            mgenlog = 'Mezzmo movie trailers successfully updated.'
            genLog(mgenlog, 'yes')

    except Exception as e:
        print (e)
        fileh.close()
        mgenlog = ' There was an error updating Mezzmo movie metdata.'
        genLog(mgenlog, 'Yes')
        db.close()


def createNfoFile(title, id, imdb_id, tagline, homepage, release_date, mpaa, collection, overview, \
    genrelist, studiolist, writerlist, producerlist, directorlist, actorlist, trailerlist, nfofolder): 

    try:
        nfofile = nfofolder + title + '.nfo'
        mgenlog = 'Target NFO file: ' + nfofile
        genLog(mgenlog)
        currTime = datetime.now().strftime('%Y-%m-%d %H:%M:%S') 
        #fileh = open(nfofile, "w")                                       #  Create NFO file
        with io.open(nfofile,'w',encoding='utf8') as fileh:
            fileh.write('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n')
            fileh.write('<!--created on ' + currTime + ' - Mezzmo Artwork Checker NFO utility 1.0.17-->\n\n')
            fileh.write('<movie>\n')
            fileh.write('    <title>' + title + '</title>\n')
            if id != None:
                fileh.write('    <tmdbid>' + id + '</tmdbid>\n')

            if imdb_id != None:
                fileh.write('    <imdbid>' + imdb_id + '</imdbid>\n')
 
            if tagline != None:
                fileh.write('    <tagline>' + tagline + '</tagline>\n')

            #if homepage != None:
            #   fileh.write('    <homepage>' + homepage + '</homepage>\n')

            if release_date != None:
                fileh.write('    <premiered>' + release_date + '</premiered>\n')
                fileh.write('    <year>' + release_date[:4] + '</year>\n')

            #if vote_average != None:
            #    fileh.write('    <rating>' + str(vote_average) + '</rating>\n')
            #else:
            #    fileh.write('    </rating>\n')

            if mpaa != None:
                fileh.write('    <mpaa>US:Rated ' + mpaa + '</mpaa>\n')

            if collection != None:
                fileh.write('    <set>\n        <name>' + collection + '</name>\n')
                fileh.write('    </set>\n')

            if overview != None:
                fileh.write('    <plot>' + overview + '</plot>\n')
                fileh.write('    <outline>' + overview + '</outline>\n')

            if genrelist != None:
                for genre in genrelist:
                    fileh.write('    <genre>' + genre + '</genre>\n')

            if studiolist != None:
                for studio in studiolist:
                    fileh.write('    <studio>' + studio + '</studio>\n')

            if writerlist != None and len(writerlist) > 0:
                for writer in writerlist:
                    fileh.write('    <writer>' + writer + '</writer>\n')

            #if producerlist != None and len(producerlist) > 0:
            #    for producer in producerlist:
            #        fileh.write('    <producer>' + producer + '</producer>\n')

            if directorlist != None and len(directorlist) > 0:
                for director in directorlist:
                    fileh.write('    <director>' + director + '</director>\n')

            #if actorlist != None:
            #    count = 1
            #    for actor in actorlist:
            #        fileh.write('    <actor>\n        <name>' + actor + '</name>\n')
            #        fileh.write('        <type>Actor</type>\n')
            #        fileh.write('        <sortorder>' + str(count) + '</sortorder>\n')
            #        fileh.write('    </actor>\n')
            #        count += 1

            #if trailerlist != None and len(trailerlist) > 0:
            #    for trailer in trailerlist:
            #        fileh.write('    <trailer>' + trailer + '</trailer>\n')    

            fileh.write('</movie>\n')
            fileh.close()
   
        mgenlog = ' NFO successful file creation: \t' + nfofile
        genLog(mgenlog, 'Yes')

    except Exception as e:
        print (e)
        fileh.close()
        mgenlog = ' There was an error creating the movie NFO file'
        genLog(mgenlog, 'Yes')
        return 0
    

def getArtwork(title, mdata, nfofolder):       # Generate artwork files

    try:
        if 'poster_path' in mdata.keys() and mdata['poster_path'] != None:
            posterurl = poster_base + mdata['poster_path']        
            posterfile = nfofolder + title + '-poster.jpg'    
            resource = urllib.request.urlopen(posterurl)
            output = open(posterfile,"wb")
            output.write(resource.read())
            output.close()
            mgenlog = ' TMDB poster file created: \t' + posterfile
            genLog(mgenlog, 'Yes')
        else:
            mgenlog = ' No poster file information found on TMDB'
            genLog(mgenlog, 'Yes') 

        if 'backdrop_path' in mdata.keys() and mdata['backdrop_path'] != None:
            backdropurl = backdrop_base + mdata['backdrop_path']        
            backdropfile = nfofolder + title + '-fanart.jpg'        
            resource = urllib.request.urlopen(backdropurl)
            output = open(backdropfile,"wb")
            output.write(resource.read())
            output.close()
            mgenlog = ' TMDB series backdrop file created: \t' + backdropfile
            genLog(mgenlog, 'Yes')
        else:
            mgenlog = ' No backdrop file information found on TMDB'
            genLog(mgenlog, 'Yes')

    except Exception as e:
        print (e)
        mgenlog = ' There was an error creating the movie artwork'
        genLog(mgenlog, 'Yes')
        return 0


def createExtrasFile(title, tmdb_id, vote_average, homepage, producerlist, actorlist, trailerlist, nfofolder):

    try:
        extfile = nfofolder + title + '-extras.txt'
        mgenlog = 'Target Extras file: ' + extfile
        genLog(mgenlog)
        currTime = datetime.now().strftime('%Y-%m-%d %H:%M:%S') 
        with io.open(extfile,'w',encoding='utf8') as fileh:
        #fileh = open(extfile, "w")                                       #  Create NFO file
            fileh.write('<!--created on ' + currTime + ' - Mezzmo Artwork Checker NFO utility 1.0.17-->\n\n')
            fileh.write('These are extras fields which can be cut/pasted into the Mezzmo video properites. \n\n')

            if tmdb_id != None:
                fileh.write('TMDB ID:\t' + str(tmdb_id) + '\n')
            else:
                fileh.write('TMDB ID:\n')

            if vote_average != None:
                fileh.write('Rating:\t\t' + str(round(vote_average / 2)) + '\n')
            else:
                fileh.write('Rating:\t\n')

            if homepage != None:
                fileh.write('Website:\t' + homepage + '\n')
            else:
                fileh.write('Website:\t\n')

            if producerlist != None:
                producerwrite = ''
                for producer in producerlist:
                    producerwrite = producerwrite + producer + ', ' 
                fileh.write('\nProducers:\n' + producerwrite.strip(', ') + '\n')           
            else:
                fileh.write('\nProducers:\n')

            if actorlist != None:
                actorwrite = ''
                for actor in actorlist:
                    actorwrite = actorwrite + actor + ', ' 
                fileh.write('\nActors:\n' + actorwrite.strip(', ') + '\n')           
            else:
                fileh.write('\nActors:\n')

            if trailerlist != None:
                trailerwrite = ''
                for trailer in trailerlist:
                    trailerwrite = trailerwrite + trailer + '\n' 
                fileh.write('\nTrailers:\n' + trailerwrite + '\n')           
            else:
                fileh.write('\nTrailers:\n')
        
            fileh.close()

        mgenlog = ' Extras info file created: \t' + extfile
        genLog(mgenlog, 'Yes')

    except Exception as e:
        print (e)
        mgenlog = ' There was an error creating the movie extras file.'
        genLog(mgenlog, 'Yes')
        return 0


def checkActorImages(actorlist):                    # Search for actor images

    try:

        mgenlog = 'Beginning NFO actor image search. ' + imgsize
        genLog(mgenlog, 'Yes')

        actdb = openActorDB()

        if len(actorlist) == 0:
            mgenlog('No actors found in movie to generate NFO images.')
            actdb.close()
            return

        fetchlist = []
        imgfound = 0

        for actor in actorlist:

            srchactor = actor + "%"
            cura = actdb.execute('SELECT actor from actorArtwork WHERE actor like ?',     \
            (srchactor,))
            actortuple = cura.fetchone()
            if not actortuple:
                #print('Actor not found in database: ' + actor)
                result = getImage(tmdb_key, actor, 'search', imgsize) 
                if result == 'tmdb_found':
                    imgfound += 1
            cura = actdb.execute('SELECT actor from actorArtwork WHERE actor like ? AND   \
            (posterFile IS NULL or posterFile = "") AND (userPosterFile IS NULL OR        \
            userPosterFile =="")',(srchactor,))  #  Check actorArtwork
            actortuple = cura.fetchone()

            if actortuple:          
                #print('Actor image not found: ' + actor)
                result = getImage(tmdb_key, actor, 'search', imgsize)
                if result == 'tmdb_found':
                    imgfound += 1
        actdb.close()

        mgenlog = 'NFO actor image search completed.'
        genLog(mgenlog, 'Yes')
        print('\n')
        mgenlog = 'Actors checked for images:\t' + str(len(actorlist))
        genLog(mgenlog, 'Yes')
        mgenlog = 'Actor images downloaded:\t' + str(imgfound)
        genLog(mgenlog, 'Yes')

    except Exception as e:
        print (e)
        mgenlog = ' There was an error creating the movie NFO actor images.'
        genLog(mgenlog, 'Yes')
        return 0
    